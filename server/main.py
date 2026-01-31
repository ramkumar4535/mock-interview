"""
Mock Interview System - FastAPI Backend

This module provides the FastAPI application for the Mock Interview System,
including endpoints for question generation, review generation, and speech-to-text.
"""

from fastapi import FastAPI, HTTPException, UploadFile, File, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from contextlib import asynccontextmanager
import google.generativeai as genai
from dotenv import load_dotenv
import os

# Import functions - updated for FastAPI compatibility
from functions.question_generation import generate_questions
from functions.review_generation import gen_review
from functions.speech_to_text import transcribe_audio, TranscriptionResult


# Load environment variables
load_dotenv()
gemini_api_key = os.getenv('GEMINI_API_KEY3')

# Global model instance
model = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager for startup and shutdown events."""
    global model
    # Startup: Initialize the Generative AI model
    genai.configure(api_key=gemini_api_key)
    model = genai.GenerativeModel(model_name="gemini-1.5-flash")
    print("✅ Gemini AI model initialized successfully")
    yield
    # Shutdown: Cleanup if needed
    print("🛑 Application shutting down")


# Initialize FastAPI app
app = FastAPI(
    title="Mock Interview System API",
    description="API for AI-powered mock interviews with question generation, speech recognition, and performance review",
    version="2.0.0",
    lifespan=lifespan
)

# Configure CORS
origins = [
    "http://localhost:3000",
    "http://localhost:3001",
    "http://127.0.0.1:3000",
    "http://127.0.0.1:3001",
    os.getenv("ALLOWED_ORIGINS", "").split(",") if os.getenv("ALLOWED_ORIGINS") else [],
]

# Flatten the origins list
flat_origins = []
for origin in origins:
    if isinstance(origin, list):
        flat_origins.extend(origin)
    elif origin:
        flat_origins.append(origin)

app.add_middleware(
    CORSMiddleware,
    allow_origins=flat_origins if flat_origins else ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Pydantic Models for Request/Response Validation
class QuestionRequest(BaseModel):
    """Request model for generating interview questions."""
    job_role: str = Field(..., min_length=1, max_length=100, description="Job role/title for the interview")
    experience_lvl: str = Field(..., description="Experience level: fresher, intermediate, or experienced")

    class Config:
        json_schema_extra = {
            "example": {
                "job_role": "Python Developer",
                "experience_lvl": "intermediate"
            }
        }


class QuestionResponse(BaseModel):
    """Response model for generated questions."""
    job_role: str
    exp_level: str
    qtns: List[str]


class ReviewRequest(BaseModel):
    """Request model for generating interview review."""
    job_role: str = Field(..., description="Job role for the interview")
    qns: List[str] = Field(..., description="List of interview questions")
    ans: List[str] = Field(..., description="List of user's answers")
    emotion: Any = Field(..., description="Emotion analysis data")
    suspiciousCount: int = Field(default=0, ge=0, description="Count of suspicious activity detected")

    class Config:
        json_schema_extra = {
            "example": {
                "job_role": "Python Developer",
                "qns": ["What is Python?", "Explain decorators"],
                "ans": ["Python is a programming language", "Decorators wrap functions"],
                "emotion": {"happy": 0.5, "neutral": 0.4},
                "suspiciousCount": 1
            }
        }


class ReviewResponse(BaseModel):
    """Response model for interview review."""
    review: str


class ErrorResponse(BaseModel):
    """Standard error response model."""
    errorMsg: str


class HealthResponse(BaseModel):
    """Health check response model."""
    status: str
    message: str
    version: str


class SpeechToTextResponse(BaseModel):
    """Response model for speech-to-text transcription."""
    transcription: str
    confidence: Optional[float] = None
    language: Optional[str] = None
    duration: Optional[float] = None
    success: bool = True


# Dependency to get the model
def get_model():
    """Dependency injection for the Gemini model."""
    if model is None:
        raise HTTPException(status_code=503, detail="AI Model not initialized")
    return model


# API Endpoints
@app.get("/", response_model=Dict[str, str])
async def home():
    """Root endpoint - Welcome message."""
    return {"message": "Welcome to Mock-Interview-System API v2.0 (FastAPI)", "status": "running"}


@app.get("/api/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    return HealthResponse(
        status="healthy",
        message="Mock Interview System API is running",
        version="2.0.0"
    )


@app.post(
    "/api/get-questions",
    response_model=QuestionResponse,
    responses={400: {"model": ErrorResponse}}
)
async def get_questions(request: QuestionRequest, ai_model=Depends(get_model)):
    """
    Generate interview questions based on job role and experience level.
    
    - **job_role**: The job title/role for the interview (e.g., "Python Developer")
    - **experience_lvl**: Experience level (fresher, intermediate, experienced)
    """
    try:
        # Pass the model to the function
        response = generate_questions(request.job_role, request.experience_lvl, ai_model)
        
        # Check if response is an error message (string) or valid questions (list)
        if not isinstance(response, list):
            raise HTTPException(status_code=400, detail=response)
        
        return QuestionResponse(
            job_role=request.job_role,
            exp_level=request.experience_lvl,
            qtns=response
        )
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error occurred while generating question: {e}")
        raise HTTPException(status_code=400, detail="Something went wrong while generating questions")


@app.post(
    "/api/get-review",
    response_model=ReviewResponse,
    responses={400: {"model": ErrorResponse}}
)
async def get_review(request: ReviewRequest, ai_model=Depends(get_model)):
    """
    Generate a comprehensive review of the interview performance.
    
    - **job_role**: The job title for the interview
    - **qns**: List of interview questions
    - **ans**: List of user's answers
    - **emotion**: Emotion analysis data from face recognition
    - **suspiciousCount**: Number of suspicious activities detected
    """
    try:
        # Pass the model to the function
        review = gen_review(
            request.job_role,
            request.qns,
            request.ans,
            request.emotion,
            request.suspiciousCount,
            ai_model
        )
        
        return ReviewResponse(review=review)
    except Exception as e:
        print(f"Error occurred while generating review: {e}")
        raise HTTPException(status_code=400, detail="Something went wrong while generating review")


@app.post(
    "/api/speech-to-text",
    response_model=SpeechToTextResponse,
    responses={
        400: {"model": ErrorResponse},
        401: {"model": ErrorResponse},
        503: {"model": ErrorResponse}
    }
)
async def speech_to_text(
    audio: UploadFile = File(..., description="Audio file to transcribe (WebM, WAV, MP3, OGG, FLAC, MP4, M4A)"),
    language: Optional[str] = None
):
    """
    Transcribe audio to text using OpenAI Whisper.
    
    Upload an audio file and receive the transcribed text.
    
    - **audio**: Audio file (max 25MB, formats: WebM, WAV, MP3, OGG, FLAC, MP4, M4A)
    - **language**: Optional language code (e.g., 'en' for English, 'es' for Spanish)
    
    Returns transcribed text with optional metadata.
    """
    try:
        result = await transcribe_audio(audio, language)
        
        return SpeechToTextResponse(
            transcription=result.transcription,
            confidence=result.confidence,
            language=result.language,
            duration=result.duration,
            success=True
        )
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error occurred during speech-to-text: {e}")
        raise HTTPException(
            status_code=500,
            detail="Something went wrong during transcription"
        )


# Exception handlers
@app.exception_handler(404)
async def not_found_handler(request, exc):
    """Handle 404 Not Found errors."""
    return JSONResponse(
        status_code=404,
        content={"status": 404, "message": "Not Found"}
    )


@app.exception_handler(500)
async def internal_error_handler(request, exc):
    """Handle 500 Internal Server errors."""
    return JSONResponse(
        status_code=500,
        content={"status": 500, "message": "Internal Server Error"}
    )


# Run with uvicorn if executed directly
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=5000,
        reload=True
    )
