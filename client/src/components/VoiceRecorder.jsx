import React, { useState, useRef, useEffect, useCallback } from 'react';
import '../css/VoiceRecorder.css';
import { FaMicrophone, FaStop, FaPlay, FaPause, FaTrash, FaSpinner } from 'react-icons/fa';
import { BiStopwatch } from 'react-icons/bi';
import axios from 'axios';

/**
 * VoiceRecorder Component
 * 
 * A reusable component for recording audio with visual feedback,
 * playback controls, and speech-to-text transcription.
 * 
 * @param {Object} props
 * @param {Function} props.onTranscriptionComplete - Callback when transcription is ready
 * @param {boolean} props.isDisabled - Whether the recorder is disabled
 * @param {number} props.maxDuration - Maximum recording duration in seconds (default: 120)
 */
function VoiceRecorder({ 
    onTranscriptionComplete, 
    isDisabled = false, 
    maxDuration = 120 
}) {
    const [isRecording, setIsRecording] = useState(false);
    const [isPaused, setIsPaused] = useState(false);
    const [isPlaying, setIsPlaying] = useState(false);
    const [isTranscribing, setIsTranscribing] = useState(false);
    const [audioBlob, setAudioBlob] = useState(null);
    const [audioUrl, setAudioUrl] = useState(null);
    const [recordingTime, setRecordingTime] = useState(0);
    const [error, setError] = useState(null);
    const [transcription, setTranscription] = useState('');
    const [audioLevel, setAudioLevel] = useState(0);
    
    const mediaRecorderRef = useRef(null);
    const audioChunksRef = useRef([]);
    const audioRef = useRef(null);
    const timerRef = useRef(null);
    const streamRef = useRef(null);
    const analyserRef = useRef(null);
    const animationRef = useRef(null);
    
    const serverURL = process.env.REACT_APP_SERVER_URL;

    // Format time as MM:SS
    const formatTime = (seconds) => {
        const mins = Math.floor(seconds / 60);
        const secs = seconds % 60;
        return `${mins}:${secs.toString().padStart(2, '0')}`;
    };

    // Cleanup function
    const cleanup = useCallback(() => {
        if (timerRef.current) {
            clearInterval(timerRef.current);
            timerRef.current = null;
        }
        if (animationRef.current) {
            cancelAnimationFrame(animationRef.current);
            animationRef.current = null;
        }
        if (streamRef.current) {
            streamRef.current.getTracks().forEach(track => track.stop());
            streamRef.current = null;
        }
        if (audioUrl) {
            URL.revokeObjectURL(audioUrl);
        }
    }, [audioUrl]);

    // Cleanup on unmount
    useEffect(() => {
        return cleanup;
    }, [cleanup]);

    // Audio level visualization
    const visualize = useCallback(() => {
        if (!analyserRef.current) return;
        
        const dataArray = new Uint8Array(analyserRef.current.frequencyBinCount);
        
        const updateLevel = () => {
            if (!analyserRef.current) return;
            analyserRef.current.getByteFrequencyData(dataArray);
            const average = dataArray.reduce((a, b) => a + b) / dataArray.length;
            setAudioLevel(average / 255);
            animationRef.current = requestAnimationFrame(updateLevel);
        };
        
        updateLevel();
    }, []);

    // Start recording
    const startRecording = async () => {
        try {
            setError(null);
            audioChunksRef.current = [];
            
            const stream = await navigator.mediaDevices.getUserMedia({ 
                audio: {
                    echoCancellation: true,
                    noiseSuppression: true,
                    autoGainControl: true
                } 
            });
            
            streamRef.current = stream;
            
            // Setup audio analysis for visualization
            const audioContext = new (window.AudioContext || window.webkitAudioContext)();
            const source = audioContext.createMediaStreamSource(stream);
            const analyser = audioContext.createAnalyser();
            analyser.fftSize = 256;
            source.connect(analyser);
            analyserRef.current = analyser;
            
            // Start visualization
            visualize();
            
            // Create MediaRecorder with supported format
            const mimeType = MediaRecorder.isTypeSupported('audio/webm;codecs=opus')
                ? 'audio/webm;codecs=opus'
                : MediaRecorder.isTypeSupported('audio/webm')
                    ? 'audio/webm'
                    : 'audio/mp4';
            
            const mediaRecorder = new MediaRecorder(stream, { mimeType });
            mediaRecorderRef.current = mediaRecorder;
            
            mediaRecorder.ondataavailable = (event) => {
                if (event.data.size > 0) {
                    audioChunksRef.current.push(event.data);
                }
            };
            
            mediaRecorder.onstop = () => {
                const blob = new Blob(audioChunksRef.current, { type: mimeType });
                setAudioBlob(blob);
                setAudioUrl(URL.createObjectURL(blob));
            };
            
            mediaRecorder.start(1000); // Collect data every second
            setIsRecording(true);
            setRecordingTime(0);
            
            // Start timer
            timerRef.current = setInterval(() => {
                setRecordingTime(prev => {
                    if (prev >= maxDuration - 1) {
                        stopRecording();
                        return prev;
                    }
                    return prev + 1;
                });
            }, 1000);
            
        } catch (err) {
            console.error('Error accessing microphone:', err);
            if (err.name === 'NotAllowedError') {
                setError('Microphone permission denied. Please allow microphone access.');
            } else if (err.name === 'NotFoundError') {
                setError('No microphone found. Please connect a microphone.');
            } else {
                setError('Failed to access microphone. Please try again.');
            }
        }
    };

    // Stop recording
    const stopRecording = () => {
        if (mediaRecorderRef.current && mediaRecorderRef.current.state !== 'inactive') {
            mediaRecorderRef.current.stop();
        }
        
        if (timerRef.current) {
            clearInterval(timerRef.current);
            timerRef.current = null;
        }
        
        if (animationRef.current) {
            cancelAnimationFrame(animationRef.current);
            animationRef.current = null;
        }
        
        if (streamRef.current) {
            streamRef.current.getTracks().forEach(track => track.stop());
            streamRef.current = null;
        }
        
        setIsRecording(false);
        setIsPaused(false);
        setAudioLevel(0);
    };

    // Delete recording
    const deleteRecording = () => {
        if (audioUrl) {
            URL.revokeObjectURL(audioUrl);
        }
        setAudioBlob(null);
        setAudioUrl(null);
        setRecordingTime(0);
        setTranscription('');
        setError(null);
        
        // Notify parent of cleared transcription
        if (onTranscriptionComplete) {
            onTranscriptionComplete('');
        }
    };

    // Play/Pause audio
    const togglePlayback = () => {
        if (!audioRef.current) return;
        
        if (isPlaying) {
            audioRef.current.pause();
        } else {
            audioRef.current.play();
        }
        setIsPlaying(!isPlaying);
    };

    // Handle audio ended
    const handleAudioEnded = () => {
        setIsPlaying(false);
    };

    // Transcribe audio
    const transcribeAudio = async () => {
        if (!audioBlob) {
            setError('No audio recorded');
            return;
        }
        
        setIsTranscribing(true);
        setError(null);
        
        try {
            const formData = new FormData();
            formData.append('audio', audioBlob, 'recording.webm');
            
            const response = await axios.post(
                `${serverURL}/api/speech-to-text`,
                formData,
                {
                    headers: {
                        'Content-Type': 'multipart/form-data',
                    },
                    timeout: 60000, // 60 second timeout
                }
            );
            
            const { transcription: text } = response.data;
            setTranscription(text);
            
            // Notify parent component
            if (onTranscriptionComplete) {
                onTranscriptionComplete(text);
            }
            
        } catch (err) {
            console.error('Transcription error:', err);
            if (err.response?.data?.detail) {
                setError(err.response.data.detail);
            } else if (err.code === 'ECONNABORTED') {
                setError('Transcription timed out. Please try again.');
            } else {
                setError('Failed to transcribe audio. Please try again.');
            }
        } finally {
            setIsTranscribing(false);
        }
    };

    // Auto-transcribe after recording stops
    useEffect(() => {
        if (audioBlob && !isRecording && !transcription) {
            transcribeAudio();
        }
    }, [audioBlob, isRecording]);

    return (
        <div className={`voice-recorder ${isDisabled ? 'disabled' : ''}`}>
            {/* Error Display */}
            {error && (
                <div className="voice-recorder-error">
                    {error}
                </div>
            )}
            
            {/* Recording Status & Timer */}
            <div className="voice-recorder-status">
                {isRecording && (
                    <>
                        <div className="recording-indicator">
                            <span className="recording-dot"></span>
                            Recording
                        </div>
                        <div className="recording-timer">
                            <BiStopwatch className="timer-icon" />
                            <span>{formatTime(recordingTime)} / {formatTime(maxDuration)}</span>
                        </div>
                    </>
                )}
                {isTranscribing && (
                    <div className="transcribing-indicator">
                        <FaSpinner className="spinner" />
                        Transcribing...
                    </div>
                )}
            </div>
            
            {/* Audio Visualization */}
            {isRecording && (
                <div className="voice-recorder-visualization">
                    <div 
                        className="audio-level-bar" 
                        style={{ transform: `scaleX(${audioLevel})` }}
                    />
                </div>
            )}
            
            {/* Controls */}
            <div className="voice-recorder-controls">
                {!isRecording && !audioBlob && (
                    <button 
                        className="record-btn"
                        onClick={startRecording}
                        disabled={isDisabled}
                        title="Start Recording"
                    >
                        <FaMicrophone />
                        <span>Record Answer</span>
                    </button>
                )}
                
                {isRecording && (
                    <button 
                        className="stop-btn"
                        onClick={stopRecording}
                        title="Stop Recording"
                    >
                        <FaStop />
                        <span>Stop</span>
                    </button>
                )}
                
                {audioBlob && !isRecording && (
                    <>
                        <button 
                            className="play-btn"
                            onClick={togglePlayback}
                            disabled={isTranscribing}
                            title={isPlaying ? "Pause" : "Play"}
                        >
                            {isPlaying ? <FaPause /> : <FaPlay />}
                        </button>
                        
                        <button 
                            className="delete-btn"
                            onClick={deleteRecording}
                            disabled={isTranscribing}
                            title="Delete Recording"
                        >
                            <FaTrash />
                        </button>
                        
                        <button 
                            className="record-btn re-record"
                            onClick={() => {
                                deleteRecording();
                                setTimeout(startRecording, 100);
                            }}
                            disabled={isTranscribing}
                            title="Re-record"
                        >
                            <FaMicrophone />
                            <span>Re-record</span>
                        </button>
                    </>
                )}
            </div>
            
            {/* Hidden Audio Element for Playback */}
            {audioUrl && (
                <audio 
                    ref={audioRef}
                    src={audioUrl}
                    onEnded={handleAudioEnded}
                    style={{ display: 'none' }}
                />
            )}
            
            {/* Transcription Preview */}
            {transcription && (
                <div className="voice-recorder-transcription">
                    <div className="transcription-label">Transcription:</div>
                    <div className="transcription-text">{transcription}</div>
                </div>
            )}
        </div>
    );
}

export default VoiceRecorder;
