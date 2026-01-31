## <img src="https://github.com/MeghanathShetty/Mock-Interview-System-Python/assets/127648939/afd19053-6bfd-4100-b859-55cd25bbd66f" alt="Image Alt Text" style="width:27px;" /> Mock Interview System

## Visit at https://mock-interview-system-python.vercel.app/

### Note : Due to API limitations, this application only functions properly on the latest browsers such as Google Chrome, Microsoft Edge, etc.
### Recommended : Google Chrome, Desktop Environment.

---

## 🚀 What's New in v2.0

- **FastAPI Backend**: Migrated from Flask to FastAPI for improved performance and async support
- **OpenAI Whisper Integration**: High-accuracy speech-to-text transcription for interview answers
- **Dual Input Modes**: Choose between live speech recognition or record & transcribe mode
- **Enhanced Voice Recording**: New VoiceRecorder component with audio visualization
- **Improved API Documentation**: Auto-generated OpenAPI docs at `/docs`

---

## Software Features

### Frontend (React)
- Modern React 18 with hooks
- Face detection and emotion analysis
- 3D model visualization with Three.js
- Dual voice input modes:
  - **Live Speech**: Real-time browser speech recognition
  - **Record & Transcribe**: Higher accuracy with OpenAI Whisper
- Responsive design for all devices

### Backend (FastAPI - Python)
- High-performance async API with FastAPI
- AI-powered question generation (Google Gemini)
- Speech-to-text transcription (OpenAI Whisper)
- Comprehensive interview review generation
- Face emotion analysis support
- Anti-cheat detection (tab switching detection)

---

## 🛠️ Technology Stack

| Component | Technology |
|-----------|------------|
| Frontend | React 18, Three.js, TensorFlow.js |
| Backend | FastAPI, Uvicorn |
| AI/ML | Google Gemini, OpenAI Whisper |
| Styling | CSS3, Bootstrap 5 |
| Testing | Pytest, React Testing Library |

---

## 📋 Prerequisites

- Node.js 18+ and npm
- Python 3.9+
- Google Gemini API key
- OpenAI API key (for speech-to-text feature)

---

## 🚀 Quick Start

### 1. Clone the Repository

```bash
git clone https://github.com/YourUsername/Mock-Interview-System.git
cd Mock-Interview-System
```

### 2. Backend Setup

```bash
cd server

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env and add your API keys:
# - GEMINI_API_KEY3=your_gemini_key
# - OPENAI_API_KEY=your_openai_key

# Start the server
uvicorn main:app --reload --port 5000
```

The API will be available at:
- **API Base URL**: http://localhost:5000
- **API Documentation**: http://localhost:5000/docs
- **Health Check**: http://localhost:5000/api/health

### 3. Frontend Setup

```bash
cd client

# Install dependencies
npm install

# Create environment file
echo "REACT_APP_SERVER_URL=http://localhost:5000" > .env

# Start development server
npm start
```

The frontend will be available at http://localhost:3000

---

## 📡 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Welcome message |
| GET | `/api/health` | Health check |
| POST | `/api/get-questions` | Generate interview questions |
| POST | `/api/get-review` | Generate interview performance review |
| POST | `/api/speech-to-text` | Transcribe audio to text |

### Speech-to-Text API

**Endpoint**: `POST /api/speech-to-text`

**Request**:
- Content-Type: `multipart/form-data`
- Body: `audio` (file) - Audio file in WebM, WAV, MP3, OGG, or FLAC format

**Response**:
```json
{
  "transcription": "Your spoken text here",
  "confidence": null,
  "language": "en",
  "duration": 5.5,
  "success": true
}
```

---

## 🔧 Environment Variables

### Server (.env)

```env
# Required
GEMINI_API_KEY3=your_gemini_api_key
OPENAI_API_KEY=your_openai_api_key

# Optional
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:3001
PORT=5000
MAX_AUDIO_SIZE_MB=25
```

### Client (.env)

```env
REACT_APP_SERVER_URL=http://localhost:5000
```

---

## 🧪 Running Tests

### Backend Tests

```bash
cd server
pytest tests/ -v
```

### Frontend Tests

```bash
cd client
npm test
```

---

## 📁 Project Structure

```
Mock-Interview-System/
├── client/                     # React Frontend
│   ├── src/
│   │   ├── components/
│   │   │   ├── FaceRecognition.jsx
│   │   │   ├── VoiceRecorder.jsx      # NEW: Audio recording
│   │   │   └── utils/
│   │   │       ├── audioUtils.js      # NEW: Audio helpers
│   │   │       ├── GlobalState.js
│   │   │       └── ...
│   │   ├── css/
│   │   │   ├── VoiceRecorder.css      # NEW: Voice recorder styles
│   │   │   └── ...
│   │   ├── pages/
│   │   │   ├── HomePage.jsx
│   │   │   ├── InterviewPage.jsx      # Updated with voice modes
│   │   │   └── ReviewPageNew.jsx
│   │   └── ...
│   └── package.json
│
├── server/                     # FastAPI Backend
│   ├── functions/
│   │   ├── emotion_analysis.py
│   │   ├── question_generation.py     # Updated for FastAPI
│   │   ├── review_generation.py       # Updated for FastAPI
│   │   ├── speech_to_text.py          # NEW: Whisper integration
│   │   └── __init__.py
│   ├── tests/
│   │   ├── test_speech_to_text.py     # NEW: STT tests
│   │   └── __init__.py
│   ├── main.py                        # FastAPI application
│   ├── requirements.txt               # Updated dependencies
│   ├── .env.example                   # NEW: Environment template
│   └── vercel.json
│
└── README.md                          # This file
```

---

## 🎯 Usage Guide

### Starting an Interview

1. Enter your job role (e.g., "Python Developer")
2. Select experience level (Fresher/Intermediate/Experienced)
3. Click "Start your interview"

### Answering Questions

Choose your preferred input method:

**Live Speech Mode (Default)**:
- Click "Answer" to start speaking
- Your speech is transcribed in real-time
- Click "Stop" when finished

**Record & Transcribe Mode** (Higher Accuracy):
- Toggle to "Record & Transcribe" mode
- Click "Record Answer" to start recording
- Click "Stop" when finished
- Wait for transcription (uses OpenAI Whisper)

### Navigation

- **Skip**: Move to next question without answering
- **Next**: Save answer and move to next question
- **Submit**: Complete interview and get review (on question 5)

---

## 🔐 Security Notes

- API keys are stored in environment variables (never commit `.env`)
- Audio files are processed temporarily and not stored
- CORS is configured for specified origins only
- Rate limiting recommended for production

---

## 📄 License

MIT License - See LICENSE file for details.

---

## Preview

### Desktop version
#### Landing Page
![image](https://github.com/MeghanathShetty/Mock-Interview-System-Python/assets/127648939/80b66b7f-f86e-4ffd-b185-b3f57e4e9a02)
#### Job-Title Input
![image](https://github.com/MeghanathShetty/Mock-Interview-System-Python/assets/127648939/263c8ffe-79a2-4dc7-9096-48e0043b23b0)

#### Interview Page
![image](https://github.com/MeghanathShetty/Mock-Interview-System-Python/assets/127648939/03e1d7b1-0405-4827-8841-87d83d7541be)

#### Review Page
![image](https://github.com/MeghanathShetty/Mock-Interview-System-Python/assets/127648939/618aadb0-5881-4410-a815-e06e9410963b)

### Mobile Version
<img src="https://github.com/MeghanathShetty/Mock-Interview-System-Python/assets/127648939/4d6acbca-6144-4aba-8d4e-3540b308fc9f" alt="Image Alt Text" style="width:300px;" />