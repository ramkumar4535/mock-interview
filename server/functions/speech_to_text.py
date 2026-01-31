"""
Speech-to-Text Module

This module handles audio transcription using OpenAI's Whisper API.
Provides functionality to convert spoken audio to text for interview answers.
"""

import os
import io
import tempfile
from typing import Optional, Dict, Any
from fastapi import UploadFile, HTTPException
from pydantic import BaseModel
from openai import OpenAI
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class TranscriptionResult(BaseModel):
    """Model for transcription results."""
    transcription: str
    confidence: Optional[float] = None
    language: Optional[str] = None
    duration: Optional[float] = None


# Supported audio formats
SUPPORTED_FORMATS = {
    "audio/webm": ".webm",
    "audio/wav": ".wav",
    "audio/mpeg": ".mp3",
    "audio/mp3": ".mp3",
    "audio/ogg": ".ogg",
    "audio/flac": ".flac",
    "audio/x-wav": ".wav",
    "audio/wave": ".wav",
    "audio/mp4": ".mp4",
    "audio/m4a": ".m4a",
    "video/webm": ".webm",  # WebM can contain audio-only streams
}

# Maximum file size (25 MB as per OpenAI limits)
MAX_FILE_SIZE = 25 * 1024 * 1024  # 25 MB in bytes


def validate_audio_file(file: UploadFile) -> str:
    """
    Validate the uploaded audio file.
    
    Args:
        file: The uploaded audio file
        
    Returns:
        File extension for the audio format
        
    Raises:
        HTTPException: If file validation fails
    """
    # Check content type
    content_type = file.content_type or ""
    
    # Handle cases where content_type might have additional parameters
    base_content_type = content_type.split(";")[0].strip().lower()
    
    if base_content_type not in SUPPORTED_FORMATS:
        # Try to determine from filename
        filename = file.filename or ""
        ext = os.path.splitext(filename)[1].lower()
        if ext not in [".webm", ".wav", ".mp3", ".ogg", ".flac", ".mp4", ".m4a"]:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported audio format: {content_type}. Supported formats: WebM, WAV, MP3, OGG, FLAC, MP4, M4A"
            )
        return ext
    
    return SUPPORTED_FORMATS[base_content_type]


async def get_file_size(file: UploadFile) -> int:
    """
    Get the size of the uploaded file.
    
    Args:
        file: The uploaded audio file
        
    Returns:
        File size in bytes
    """
    # Read to get size, then reset
    content = await file.read()
    size = len(content)
    # Reset file position
    await file.seek(0)
    return size


async def transcribe_audio(
    audio_file: UploadFile,
    language: Optional[str] = None
) -> TranscriptionResult:
    """
    Transcribe audio using OpenAI's Whisper API.
    
    Args:
        audio_file: The uploaded audio file to transcribe
        language: Optional language code (e.g., 'en' for English)
        
    Returns:
        TranscriptionResult with transcription text and metadata
        
    Raises:
        HTTPException: If transcription fails
    """
    # Get OpenAI API key
    openai_api_key = os.getenv("OPENAI_API_KEY")
    if not openai_api_key:
        raise HTTPException(
            status_code=503,
            detail="OpenAI API key not configured. Please set OPENAI_API_KEY environment variable."
        )
    
    # Validate file format
    file_extension = validate_audio_file(audio_file)
    
    # Check file size
    file_size = await get_file_size(audio_file)
    if file_size > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail=f"File too large. Maximum size is 25MB, got {file_size / (1024 * 1024):.2f}MB"
        )
    
    if file_size == 0:
        raise HTTPException(
            status_code=400,
            detail="Empty audio file received"
        )
    
    try:
        # Initialize OpenAI client
        client = OpenAI(api_key=openai_api_key)
        
        # Read file content
        content = await audio_file.read()
        
        # Create a temporary file for the API call
        # Whisper API requires a file-like object with a filename
        with tempfile.NamedTemporaryFile(
            suffix=file_extension,
            delete=False
        ) as temp_file:
            temp_file.write(content)
            temp_file_path = temp_file.name
        
        try:
            # Open the temp file and transcribe
            with open(temp_file_path, "rb") as audio:
                # Prepare transcription parameters
                transcription_params = {
                    "model": "whisper-1",
                    "file": audio,
                    "response_format": "verbose_json"  # Get additional metadata
                }
                
                # Add language if specified
                if language:
                    transcription_params["language"] = language
                
                # Call Whisper API
                response = client.audio.transcriptions.create(**transcription_params)
            
            # Extract results
            transcription_text = response.text.strip()
            
            # Handle empty transcription (silent audio)
            if not transcription_text:
                return TranscriptionResult(
                    transcription="",
                    confidence=None,
                    language=getattr(response, 'language', None),
                    duration=getattr(response, 'duration', None)
                )
            
            return TranscriptionResult(
                transcription=transcription_text,
                confidence=None,  # Whisper doesn't provide confidence scores in standard API
                language=getattr(response, 'language', None),
                duration=getattr(response, 'duration', None)
            )
            
        finally:
            # Clean up temporary file
            try:
                os.unlink(temp_file_path)
            except OSError:
                pass
                
    except HTTPException:
        raise
    except Exception as e:
        error_message = str(e)
        
        # Handle specific OpenAI errors
        if "invalid_api_key" in error_message.lower():
            raise HTTPException(
                status_code=401,
                detail="Invalid OpenAI API key"
            )
        elif "rate_limit" in error_message.lower():
            raise HTTPException(
                status_code=429,
                detail="OpenAI rate limit exceeded. Please try again later."
            )
        elif "insufficient_quota" in error_message.lower():
            raise HTTPException(
                status_code=402,
                detail="OpenAI quota exceeded. Please check your billing."
            )
        else:
            print(f"Speech-to-text error: {e}")
            raise HTTPException(
                status_code=500,
                detail=f"Failed to transcribe audio: {error_message}"
            )


async def transcribe_audio_bytes(
    audio_data: bytes,
    filename: str = "audio.webm",
    content_type: str = "audio/webm",
    language: Optional[str] = None
) -> TranscriptionResult:
    """
    Transcribe audio from raw bytes.
    
    Args:
        audio_data: Raw audio bytes
        filename: Original filename
        content_type: MIME type of the audio
        language: Optional language code
        
    Returns:
        TranscriptionResult with transcription text and metadata
    """
    # Create a mock UploadFile from bytes
    class MockUploadFile:
        def __init__(self, data: bytes, name: str, ctype: str):
            self._data = data
            self.filename = name
            self.content_type = ctype
            self._position = 0
        
        async def read(self):
            return self._data
        
        async def seek(self, position: int):
            self._position = position
    
    mock_file = MockUploadFile(audio_data, filename, content_type)
    return await transcribe_audio(mock_file, language)
