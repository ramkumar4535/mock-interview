"""
Tests for Speech-to-Text functionality.

These tests verify the speech-to-text endpoint and related functions.
Note: Some tests require OPENAI_API_KEY to be set for integration testing.
"""

import pytest
import io
import os
from unittest.mock import MagicMock, patch, AsyncMock
from fastapi.testclient import TestClient
from fastapi import UploadFile

# Add parent directory to path for imports
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import app
from functions.speech_to_text import (
    validate_audio_file,
    TranscriptionResult,
    SUPPORTED_FORMATS,
    MAX_FILE_SIZE
)


client = TestClient(app)


class TestValidateAudioFile:
    """Tests for audio file validation."""
    
    def test_valid_webm_format(self):
        """Test that WebM audio format is accepted."""
        mock_file = MagicMock(spec=UploadFile)
        mock_file.content_type = "audio/webm"
        mock_file.filename = "test.webm"
        
        result = validate_audio_file(mock_file)
        assert result == ".webm"
    
    def test_valid_wav_format(self):
        """Test that WAV audio format is accepted."""
        mock_file = MagicMock(spec=UploadFile)
        mock_file.content_type = "audio/wav"
        mock_file.filename = "test.wav"
        
        result = validate_audio_file(mock_file)
        assert result == ".wav"
    
    def test_valid_mp3_format(self):
        """Test that MP3 audio format is accepted."""
        mock_file = MagicMock(spec=UploadFile)
        mock_file.content_type = "audio/mpeg"
        mock_file.filename = "test.mp3"
        
        result = validate_audio_file(mock_file)
        assert result == ".mp3"
    
    def test_valid_ogg_format(self):
        """Test that OGG audio format is accepted."""
        mock_file = MagicMock(spec=UploadFile)
        mock_file.content_type = "audio/ogg"
        mock_file.filename = "test.ogg"
        
        result = validate_audio_file(mock_file)
        assert result == ".ogg"
    
    def test_invalid_format_rejected(self):
        """Test that unsupported formats are rejected."""
        mock_file = MagicMock(spec=UploadFile)
        mock_file.content_type = "text/plain"
        mock_file.filename = "test.txt"
        
        with pytest.raises(Exception):  # HTTPException
            validate_audio_file(mock_file)
    
    def test_fallback_to_filename_extension(self):
        """Test that validation falls back to filename extension."""
        mock_file = MagicMock(spec=UploadFile)
        mock_file.content_type = "application/octet-stream"
        mock_file.filename = "audio.mp3"
        
        result = validate_audio_file(mock_file)
        assert result == ".mp3"


class TestSpeechToTextEndpoint:
    """Tests for the /api/speech-to-text endpoint."""
    
    def test_endpoint_exists(self):
        """Test that the endpoint is accessible."""
        # Without a file, should return 422 (validation error)
        response = client.post("/api/speech-to-text")
        assert response.status_code == 422
    
    def test_missing_audio_file(self):
        """Test error handling when no audio file is provided."""
        response = client.post("/api/speech-to-text")
        assert response.status_code == 422
    
    @patch.dict(os.environ, {"OPENAI_API_KEY": ""})
    def test_missing_api_key(self):
        """Test error handling when API key is not configured."""
        # Create a mock audio file
        audio_content = b"fake audio content"
        files = {"audio": ("test.webm", io.BytesIO(audio_content), "audio/webm")}
        
        response = client.post("/api/speech-to-text", files=files)
        # Should return 503 for service unavailable
        assert response.status_code in [503, 500, 400]
    
    def test_empty_file_rejected(self):
        """Test that empty audio files are rejected."""
        files = {"audio": ("test.webm", io.BytesIO(b""), "audio/webm")}
        
        response = client.post("/api/speech-to-text", files=files)
        # Should return 400 for bad request
        assert response.status_code in [400, 500, 503]


class TestHealthEndpoint:
    """Tests for the health check endpoint."""
    
    def test_health_check(self):
        """Test that health check returns healthy status."""
        response = client.get("/api/health")
        assert response.status_code == 200
        
        data = response.json()
        assert data["status"] == "healthy"
        assert "message" in data
        assert "version" in data


class TestRootEndpoint:
    """Tests for the root endpoint."""
    
    def test_root_endpoint(self):
        """Test that root endpoint returns welcome message."""
        response = client.get("/")
        assert response.status_code == 200
        
        data = response.json()
        assert "message" in data
        assert "Mock-Interview-System" in data["message"]


class TestTranscriptionResult:
    """Tests for TranscriptionResult model."""
    
    def test_basic_result(self):
        """Test creating a basic transcription result."""
        result = TranscriptionResult(transcription="Hello world")
        assert result.transcription == "Hello world"
        assert result.confidence is None
        assert result.language is None
        assert result.duration is None
    
    def test_full_result(self):
        """Test creating a transcription result with all fields."""
        result = TranscriptionResult(
            transcription="Hello world",
            confidence=0.95,
            language="en",
            duration=5.5
        )
        assert result.transcription == "Hello world"
        assert result.confidence == 0.95
        assert result.language == "en"
        assert result.duration == 5.5
    
    def test_empty_transcription(self):
        """Test handling empty transcription."""
        result = TranscriptionResult(transcription="")
        assert result.transcription == ""


class TestConstants:
    """Tests for module constants."""
    
    def test_supported_formats(self):
        """Test that common formats are supported."""
        assert "audio/webm" in SUPPORTED_FORMATS
        assert "audio/wav" in SUPPORTED_FORMATS
        assert "audio/mpeg" in SUPPORTED_FORMATS
    
    def test_max_file_size(self):
        """Test that max file size is reasonable."""
        # 25 MB limit
        assert MAX_FILE_SIZE == 25 * 1024 * 1024


class TestGetQuestionsEndpoint:
    """Tests for the /api/get-questions endpoint."""
    
    def test_endpoint_exists(self):
        """Test that the endpoint is accessible."""
        response = client.post(
            "/api/get-questions",
            json={"job_role": "test", "experience_lvl": "fresher"}
        )
        # Should not be 404
        assert response.status_code != 404
    
    def test_missing_required_fields(self):
        """Test error handling when required fields are missing."""
        response = client.post("/api/get-questions", json={})
        assert response.status_code == 422  # Validation error


class TestGetReviewEndpoint:
    """Tests for the /api/get-review endpoint."""
    
    def test_endpoint_exists(self):
        """Test that the endpoint is accessible."""
        response = client.post(
            "/api/get-review",
            json={
                "job_role": "test",
                "qns": ["question"],
                "ans": ["answer"],
                "emotion": {},
                "suspiciousCount": 0
            }
        )
        # Should not be 404
        assert response.status_code != 404
    
    def test_missing_required_fields(self):
        """Test error handling when required fields are missing."""
        response = client.post("/api/get-review", json={})
        assert response.status_code == 422  # Validation error


# Integration tests (require OPENAI_API_KEY)
@pytest.mark.skipif(
    not os.getenv("OPENAI_API_KEY"),
    reason="OPENAI_API_KEY not set"
)
class TestSpeechToTextIntegration:
    """Integration tests for speech-to-text (require API key)."""
    
    def test_transcribe_real_audio(self):
        """Test transcribing a real audio file."""
        # This test would require an actual audio file
        # Skipped in unit tests
        pass


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
