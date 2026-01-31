/**
 * Audio Utilities
 * 
 * Helper functions for audio recording, validation, and conversion.
 */

// Supported audio formats
export const SUPPORTED_AUDIO_FORMATS = [
    'audio/webm',
    'audio/webm;codecs=opus',
    'audio/wav',
    'audio/mpeg',
    'audio/mp3',
    'audio/ogg',
    'audio/flac',
    'audio/mp4',
    'audio/m4a'
];

// Maximum file size (25 MB)
export const MAX_AUDIO_SIZE_MB = 25;
export const MAX_AUDIO_SIZE_BYTES = MAX_AUDIO_SIZE_MB * 1024 * 1024;

/**
 * Check if the browser supports audio recording
 * @returns {boolean} True if supported
 */
export const isRecordingSupported = () => {
    return !!(
        navigator.mediaDevices && 
        navigator.mediaDevices.getUserMedia && 
        window.MediaRecorder
    );
};

/**
 * Get the best supported audio MIME type for recording
 * @returns {string} Supported MIME type
 */
export const getBestAudioMimeType = () => {
    const types = [
        'audio/webm;codecs=opus',
        'audio/webm',
        'audio/ogg;codecs=opus',
        'audio/mp4',
    ];
    
    for (const type of types) {
        if (MediaRecorder.isTypeSupported(type)) {
            return type;
        }
    }
    
    return 'audio/webm'; // Fallback
};

/**
 * Validate an audio file
 * @param {File|Blob} file - The audio file to validate
 * @returns {Object} Validation result { valid: boolean, error?: string }
 */
export const validateAudioFile = (file) => {
    if (!file) {
        return { valid: false, error: 'No file provided' };
    }
    
    // Check file size
    if (file.size > MAX_AUDIO_SIZE_BYTES) {
        return { 
            valid: false, 
            error: `File too large. Maximum size is ${MAX_AUDIO_SIZE_MB}MB, got ${(file.size / (1024 * 1024)).toFixed(2)}MB` 
        };
    }
    
    // Check file size is not zero
    if (file.size === 0) {
        return { valid: false, error: 'File is empty' };
    }
    
    // Check content type if available
    if (file.type) {
        const baseType = file.type.split(';')[0].toLowerCase();
        const isSupported = SUPPORTED_AUDIO_FORMATS.some(format => 
            format.startsWith(baseType)
        );
        
        if (!isSupported) {
            return { 
                valid: false, 
                error: `Unsupported audio format: ${file.type}. Supported: WebM, WAV, MP3, OGG, FLAC, MP4, M4A` 
            };
        }
    }
    
    return { valid: true };
};

/**
 * Get the duration of an audio blob
 * @param {Blob} blob - The audio blob
 * @returns {Promise<number>} Duration in seconds
 */
export const getAudioDuration = (blob) => {
    return new Promise((resolve, reject) => {
        const audio = new Audio();
        const url = URL.createObjectURL(blob);
        
        audio.addEventListener('loadedmetadata', () => {
            URL.revokeObjectURL(url);
            if (audio.duration === Infinity) {
                // Handle streaming audio that may not have duration
                audio.currentTime = Number.MAX_SAFE_INTEGER;
                audio.ontimeupdate = () => {
                    audio.ontimeupdate = null;
                    audio.currentTime = 0;
                    resolve(audio.duration);
                };
            } else {
                resolve(audio.duration);
            }
        });
        
        audio.addEventListener('error', (e) => {
            URL.revokeObjectURL(url);
            reject(new Error('Failed to load audio: ' + (e.message || 'Unknown error')));
        });
        
        audio.src = url;
    });
};

/**
 * Convert audio blob to base64 string
 * @param {Blob} blob - The audio blob
 * @returns {Promise<string>} Base64 encoded string
 */
export const blobToBase64 = (blob) => {
    return new Promise((resolve, reject) => {
        const reader = new FileReader();
        reader.onloadend = () => {
            resolve(reader.result);
        };
        reader.onerror = reject;
        reader.readAsDataURL(blob);
    });
};

/**
 * Convert base64 string back to blob
 * @param {string} base64 - Base64 encoded string
 * @param {string} mimeType - MIME type of the audio
 * @returns {Blob} Audio blob
 */
export const base64ToBlob = (base64, mimeType = 'audio/webm') => {
    const byteString = atob(base64.split(',')[1]);
    const ab = new ArrayBuffer(byteString.length);
    const ia = new Uint8Array(ab);
    
    for (let i = 0; i < byteString.length; i++) {
        ia[i] = byteString.charCodeAt(i);
    }
    
    return new Blob([ab], { type: mimeType });
};

/**
 * Format seconds to MM:SS string
 * @param {number} seconds - Time in seconds
 * @returns {string} Formatted time string
 */
export const formatTime = (seconds) => {
    const mins = Math.floor(seconds / 60);
    const secs = Math.floor(seconds % 60);
    return `${mins}:${secs.toString().padStart(2, '0')}`;
};

/**
 * Request microphone permission
 * @returns {Promise<MediaStream>} Media stream
 */
export const requestMicrophonePermission = async () => {
    try {
        const stream = await navigator.mediaDevices.getUserMedia({ 
            audio: {
                echoCancellation: true,
                noiseSuppression: true,
                autoGainControl: true
            } 
        });
        return stream;
    } catch (error) {
        if (error.name === 'NotAllowedError') {
            throw new Error('Microphone permission denied. Please allow microphone access.');
        } else if (error.name === 'NotFoundError') {
            throw new Error('No microphone found. Please connect a microphone.');
        } else {
            throw new Error('Failed to access microphone: ' + error.message);
        }
    }
};

/**
 * Check if microphone permission is granted
 * @returns {Promise<string>} Permission state: 'granted', 'denied', or 'prompt'
 */
export const checkMicrophonePermission = async () => {
    try {
        const result = await navigator.permissions.query({ name: 'microphone' });
        return result.state;
    } catch (error) {
        // Fallback for browsers that don't support permissions API
        return 'prompt';
    }
};

/**
 * Create an audio visualizer using Web Audio API
 * @param {MediaStream} stream - Media stream from getUserMedia
 * @returns {Object} Object with analyser and getLevel function
 */
export const createAudioVisualizer = (stream) => {
    const audioContext = new (window.AudioContext || window.webkitAudioContext)();
    const source = audioContext.createMediaStreamSource(stream);
    const analyser = audioContext.createAnalyser();
    
    analyser.fftSize = 256;
    source.connect(analyser);
    
    const dataArray = new Uint8Array(analyser.frequencyBinCount);
    
    return {
        analyser,
        audioContext,
        getLevel: () => {
            analyser.getByteFrequencyData(dataArray);
            const average = dataArray.reduce((a, b) => a + b) / dataArray.length;
            return average / 255; // Normalize to 0-1
        },
        close: () => {
            audioContext.close();
        }
    };
};

export default {
    isRecordingSupported,
    getBestAudioMimeType,
    validateAudioFile,
    getAudioDuration,
    blobToBase64,
    base64ToBlob,
    formatTime,
    requestMicrophonePermission,
    checkMicrophonePermission,
    createAudioVisualizer,
    SUPPORTED_AUDIO_FORMATS,
    MAX_AUDIO_SIZE_MB,
    MAX_AUDIO_SIZE_BYTES
};
