# Frontend Run Details

## Overview

The Mock Interview System frontend is built with **React 18** and provides:
- Interactive interview interface
- Face detection and emotion analysis
- Dual voice input modes (Live Speech & Record/Transcribe)
- 3D model visualization
- Performance review display

---

## Prerequisites

- **Node.js**: 18.x or higher
- **npm**: 9.x or higher (comes with Node.js)
- **Modern Browser**: Chrome, Edge, Firefox, or Safari

---

## Installation

### Step 1: Navigate to Client Directory

```bash
cd client
```

### Step 2: Install Dependencies

```bash
npm install
```

This installs all packages from `package.json` including:
- `react` - UI framework
- `react-router-dom` - Routing
- `axios` - HTTP client
- `react-speech-recognition` - Browser speech API
- `face-api.js` - Face detection
- `@react-three/fiber` - 3D rendering
- `react-toastify` - Notifications

---

## Configuration

### Step 1: Create Environment File

Create a `.env` file in the `client` directory:

```bash
touch .env
```

### Step 2: Add Environment Variables

```env
# Backend API URL (Required)
REACT_APP_SERVER_URL=http://localhost:5000
```

**For Production:**
```env
REACT_APP_SERVER_URL=https://your-api-domain.com
```

---

## Running the Application

### Development Mode

```bash
npm start
```

This will:
- Start development server on `http://localhost:3000`
- Enable hot reloading
- Show detailed error messages

### Production Build

```bash
# Create optimized build
npm run build

# Serve the build locally (requires serve)
npx serve -s build
```

---

## Application URLs

| URL | Description |
|-----|-------------|
| http://localhost:3000 | Home Page |
| http://localhost:3000/interview | Interview Page |
| http://localhost:3000/review | Review Page |

---

## Features Guide

### Home Page (`/`)
1. Click "Get Started"
2. Enter job role (e.g., "Python Developer")
3. Select experience level (Fresher/Intermediate/Experienced)
4. Click "Start your interview"

### Interview Page (`/interview`)

#### Voice Input Modes

**Live Speech Mode (Default):**
- Uses browser's Web Speech API
- Real-time transcription as you speak
- Click "Answer" → Speak → Click "Stop"

**Record & Transcribe Mode:**
- Toggle to "Record & Transcribe" button
- Records audio and sends to backend
- Uses OpenAI Whisper for higher accuracy
- Click "Record Answer" → Speak → Click "Stop" → Wait for transcription

#### Navigation
- **Skip**: Move to next question without answering
- **Next**: Save answer and proceed
- **Submit**: Complete interview (on question 5)

#### Face Detection
- Allow camera access when prompted
- Detects face presence and emotions
- Shows warning if face not detected

### Review Page (`/review`)
- Displays AI-generated performance review
- Shows feedback based on answers and emotions
- Click "Take Interview" to start again

---

## Browser Permissions

The app requires these permissions:

| Permission | Usage | Required For |
|------------|-------|--------------|
| Microphone | Voice recording | Both input modes |
| Camera | Face detection | Emotion analysis |

**To reset permissions:**
- Chrome: Click lock icon in URL bar → Site settings
- Firefox: Click lock icon → Clear cookies and site data
- Safari: Preferences → Websites → Camera/Microphone

---

## Running Tests

```bash
# Run all tests
npm test

# Run with coverage
npm test -- --coverage

# Run specific test file
npm test -- --testPathPattern=InterviewPage
```

---

## Troubleshooting

### Issue: `npm install` fails
```bash
# Clear npm cache
npm cache clean --force

# Delete node_modules and reinstall
rm -rf node_modules package-lock.json
npm install
```

### Issue: App won't connect to backend
1. Verify backend is running on correct port
2. Check `REACT_APP_SERVER_URL` in `.env`
3. Restart frontend after changing `.env`
4. Check browser console for CORS errors

### Issue: Speech recognition not working
- Use Chrome or Edge (best support)
- Allow microphone permission
- Check if mic is working in other apps
- Try "Record & Transcribe" mode instead

### Issue: Camera/Face detection not working
- Allow camera permission
- Check if camera is in use by another app
- Try refreshing the page
- Ensure good lighting

### Issue: 3D models not loading
- Wait for assets to download (first load)
- Check browser console for errors
- Try clearing browser cache

### Issue: Page shows blank/white screen
```bash
# Check for JavaScript errors in browser console
# Press F12 → Console tab

# Try clearing cache and reload
# Ctrl+Shift+R (Windows) or Cmd+Shift+R (Mac)
```

---

## Project Structure

```
client/
├── public/
│   ├── index.html           # HTML template
│   ├── assets/              # Static assets (videos, 3D models)
│   └── models/              # Face detection models
├── src/
│   ├── App.js               # Main app component
│   ├── index.js             # Entry point
│   ├── components/
│   │   ├── FaceRecognition.jsx   # Face detection component
│   │   ├── VoiceRecorder.jsx     # Audio recording component
│   │   └── utils/
│   │       ├── GlobalState.js    # React context state
│   │       ├── audioUtils.js     # Audio helper functions
│   │       ├── Canvas3D.jsx      # 3D model renderer
│   │       └── toastStyle.js     # Toast notifications
│   ├── pages/
│   │   ├── HomePage.jsx          # Landing page
│   │   ├── InterviewPage.jsx     # Interview interface
│   │   └── ReviewPageNew.jsx     # Review display
│   └── css/
│       ├── HomePage.css
│       ├── InterviewPage.css
│       ├── ReviewPageNew.css
│       ├── FaceRecognition.css
│       └── VoiceRecorder.css
├── package.json             # Dependencies
├── package-lock.json        # Lock file
└── webpack.config.js        # Webpack configuration
```

---

## Environment Variables Reference

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `REACT_APP_SERVER_URL` | Yes | - | Backend API base URL |

**Note:** All React environment variables must start with `REACT_APP_`

---

## Available Scripts

| Command | Description |
|---------|-------------|
| `npm start` | Start development server |
| `npm run build` | Create production build |
| `npm test` | Run test suite |
| `npm run eject` | Eject from Create React App |

---

## Deployment

### Vercel

```bash
# Install Vercel CLI
npm i -g vercel

# Deploy
vercel --prod
```

Add environment variable in Vercel dashboard:
- `REACT_APP_SERVER_URL` = Your backend URL

### Netlify

1. Connect GitHub repository
2. Build command: `npm run build`
3. Publish directory: `build`
4. Add environment variables in site settings

### Manual (Static Hosting)

```bash
# Build the app
npm run build

# The 'build' folder contains static files
# Upload to any static hosting (S3, GitHub Pages, etc.)
```

---

## Browser Compatibility

| Browser | Version | Support Level |
|---------|---------|---------------|
| Chrome | 90+ | ✅ Full |
| Edge | 90+ | ✅ Full |
| Firefox | 85+ | ⚠️ Limited speech recognition |
| Safari | 14+ | ⚠️ Limited speech recognition |

**Recommended:** Google Chrome for best experience

---

## Performance Tips

1. **Allow face detection models to load** - First load may take a few seconds
2. **Use good lighting** - Improves face detection accuracy
3. **Speak clearly** - Improves transcription accuracy
4. **Use headphones** - Reduces audio echo
5. **Close other camera apps** - Prevents camera conflicts

---

## Quick Start Summary

```bash
# 1. Navigate to client
cd client

# 2. Install dependencies
npm install

# 3. Create environment file
echo "REACT_APP_SERVER_URL=http://localhost:5000" > .env

# 4. Start the app
npm start

# 5. Open browser
# Navigate to http://localhost:3000
```

---

## Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `Enter` | Submit/Next (when available) |
| `Escape` | Stop recording |
| `Tab` | Navigate between buttons |

---

## Support

If you encounter issues:
1. Check browser console for errors (F12)
2. Verify backend is running
3. Check network tab for API failures
4. Clear browser cache and cookies
5. Try a different browser
