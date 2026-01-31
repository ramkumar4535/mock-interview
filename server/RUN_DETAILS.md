# Backend Run Details

## Overview

The Mock Interview System backend is built with **FastAPI** and provides API endpoints for:
- Interview question generation (Google Gemini AI)
- Speech-to-text transcription (OpenAI Whisper)
- Interview performance review generation

---

## Prerequisites

- **Python**: 3.9 or higher
- **pip**: Python package manager
- **API Keys**:
  - Google Gemini API key
  - OpenAI API key (for speech-to-text)

---

## Installation

### Step 1: Navigate to Server Directory

```bash
cd server
```

### Step 2: Create Virtual Environment (Recommended)

**Linux/macOS:**
```bash
python -m venv venv
source venv/bin/activate
```

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

This installs:
- `fastapi` - Web framework
- `uvicorn` - ASGI server
- `pydantic` - Data validation
- `python-multipart` - File uploads
- `google-generativeai` - Gemini AI
- `openai` - Whisper STT
- `python-dotenv` - Environment variables
- `pytest` - Testing framework

---

## Configuration

### Step 1: Create Environment File

```bash
cp .env.example .env
```

### Step 2: Edit `.env` File

Open `.env` and add your API keys:

```env
# Required - Google Gemini API Key
# Get from: https://makersuite.google.com/app/apikey
GEMINI_API_KEY3=your_gemini_api_key_here

# Required - OpenAI API Key (for Speech-to-Text)
# Get from: https://platform.openai.com/api-keys
OPENAI_API_KEY=sk-your_openai_api_key_here

# Optional - CORS Origins (comma-separated)
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:3001

# Optional - Server Port
PORT=5000
```

---

## Running the Server

### Development Mode (with auto-reload)

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 5000
```

### Production Mode

```bash
uvicorn main:app --host 0.0.0.0 --port 5000 --workers 4
```

### Using Python directly

```bash
python main.py
```

---

## Server URLs

Once running, the server is accessible at:

| URL | Description |
|-----|-------------|
| http://localhost:5000 | Base URL |
| http://localhost:5000/docs | Swagger API Documentation |
| http://localhost:5000/redoc | ReDoc API Documentation |
| http://localhost:5000/api/health | Health Check Endpoint |

---

## API Endpoints

### Health Check
```
GET /api/health
```
Returns server health status.

### Generate Questions
```
POST /api/get-questions
Content-Type: application/json

{
  "job_role": "Python Developer",
  "experience_lvl": "intermediate"
}
```

### Generate Review
```
POST /api/get-review
Content-Type: application/json

{
  "job_role": "Python Developer",
  "qns": ["Question 1", "Question 2"],
  "ans": ["Answer 1", "Answer 2"],
  "emotion": {"happy": 0.5, "neutral": 0.5},
  "suspiciousCount": 0
}
```

### Speech-to-Text
```
POST /api/speech-to-text
Content-Type: multipart/form-data

audio: <audio_file>
```

Supported audio formats: WebM, WAV, MP3, OGG, FLAC, MP4, M4A

---

## Running Tests

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ -v --cov=.

# Run specific test file
pytest tests/test_speech_to_text.py -v
```

---

## Troubleshooting

### Issue: Module not found errors
```bash
# Ensure you're in the virtual environment
source venv/bin/activate  # Linux/macOS
venv\Scripts\activate     # Windows

# Reinstall dependencies
pip install -r requirements.txt
```

### Issue: API key errors
- Verify `.env` file exists and contains valid keys
- Check that keys don't have extra spaces or quotes
- Ensure Gemini API key is named `GEMINI_API_KEY3`

### Issue: CORS errors from frontend
- Add your frontend URL to `ALLOWED_ORIGINS` in `.env`
- Restart the server after changing `.env`

### Issue: Port already in use
```bash
# Use a different port
uvicorn main:app --reload --port 5001
```

### Issue: Speech-to-text not working
- Verify `OPENAI_API_KEY` is set correctly
- Check OpenAI account has available credits
- Ensure audio file is under 25MB

---

## Project Structure

```
server/
├── main.py                    # FastAPI application entry point
├── requirements.txt           # Python dependencies
├── .env.example              # Environment template
├── .env                      # Your environment variables (not in git)
├── vercel.json               # Vercel deployment config
├── app_flask_backup.py       # Original Flask app (backup)
├── functions/
│   ├── __init__.py
│   ├── question_generation.py  # AI question generation
│   ├── review_generation.py    # AI review generation
│   ├── speech_to_text.py       # OpenAI Whisper integration
│   └── emotion_analysis.py     # Emotion analysis (unused)
└── tests/
    ├── __init__.py
    └── test_speech_to_text.py  # Unit tests
```

---

## Environment Variables Reference

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `GEMINI_API_KEY3` | Yes | - | Google Gemini API key |
| `OPENAI_API_KEY` | Yes | - | OpenAI API key for Whisper |
| `ALLOWED_ORIGINS` | No | `*` | CORS allowed origins |
| `PORT` | No | `5000` | Server port |
| `MAX_AUDIO_SIZE_MB` | No | `25` | Max audio file size |

---

## Deployment

### Vercel

The `vercel.json` is pre-configured. Deploy with:

```bash
vercel --prod
```

### Docker (Optional)

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "5000"]
```

```bash
docker build -t mock-interview-api .
docker run -p 5000:5000 --env-file .env mock-interview-api
```

---

## Quick Start Summary

```bash
# 1. Setup
cd server
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 2. Configure
cp .env.example .env
# Edit .env with your API keys

# 3. Run
uvicorn main:app --reload --port 5000

# 4. Test
# Open http://localhost:5000/docs in browser
```
