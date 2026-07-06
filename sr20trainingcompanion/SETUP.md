# SR20 Training Companion - Setup Guide

This guide will help you get your SR20 Training Companion up and running on your devices.

## Prerequisites

Before you begin, ensure you have:

1. **Python 3.11 or higher** - [Download Python](https://www.python.org/downloads/)
2. **Node.js 18 or higher** - [Download Node.js](https://nodejs.org/)
3. **Anthropic API Key** - Get one from [Anthropic Console](https://console.anthropic.com/)

## Step-by-Step Setup

### 1. Get Your Anthropic API Key

1. Go to https://console.anthropic.com/
2. Sign up or log in
3. Navigate to API Keys
4. Create a new API key
5. Copy the key (you'll need it in step 3)

### 2. Clone and Navigate to Project

```bash
cd sr20-training-companion
```

### 3. Configure Environment Variables

Copy the example environment file and add your API key:

```bash
cp .env.example .env
```

Edit `.env` and add your Anthropic API key:
```
ANTHROPIC_API_KEY=your_actual_api_key_here
```

### 4. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
# venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# The database will be created automatically on first run
```

### 5. Frontend Setup

Open a new terminal window:

```bash
cd frontend

# Install dependencies
npm install

# Create environment file
cp .env.example .env
```

### 6. Start the Application

You'll need two terminal windows:

**Terminal 1 - Backend:**
```bash
cd backend
source venv/bin/activate  # On Windows: venv\Scripts\activate
python main.py
```

The backend will start on http://localhost:8000

**Terminal 2 - Frontend:**
```bash
cd frontend
npm start
```

The frontend will start on http://localhost:3000 and open in your browser.

## First Steps

1. **Upload Documents**: Go to the "Documents" tab and upload your:
   - SR20 POH (PDF)
   - Checklists (PDF)
   - Training syllabus (PDF, text, or markdown)
   - Lesson notes (text, markdown, or PDF)

2. **Wait for Processing**: Documents will be automatically processed and indexed. This may take a few moments for large PDFs.

3. **Start Asking Questions**: Go to the "Q&A" tab and try asking:
   - "What are the V-speeds for the SR20?"
   - "What's the procedure for a CAPS deployment?"
   - "Walk me through the fuel system"

4. **Use Voice Input** (if supported by your browser):
   - Click the microphone icon
   - Speak your question
   - The app will transcribe and search automatically

5. **Log Training**: Use the "Training Log" tab to record sessions and track milestones.

6. **Track Requirements**: Use the "Requirements" tab to track flight hours, ground school, and endorsements.

## Accessing from Different Devices

### On Your MacBook
Just access http://localhost:3000 while the app is running.

### On Your iPhone/iPad (Same WiFi Network)

1. Find your computer's IP address:
   ```bash
   # macOS/Linux
   ipconfig getifaddr en0
   # Or check System Preferences -> Network
   ```

2. Update `.env` in the backend to allow your local network:
   ```
   CORS_ORIGINS=http://localhost:3000,http://127.0.0.1:3000,http://YOUR_IP:3000
   ```

3. Access from your mobile device:
   ```
   http://YOUR_IP:3000
   ```

## Troubleshooting

### Backend won't start

**Error: "No module named 'app'"**
- Make sure you're in the `backend` directory
- Verify virtual environment is activated

**Error: "ANTHROPIC_API_KEY not set"**
- Check that `.env` file exists in the backend directory
- Verify the API key is correctly set in `.env`

### Frontend won't start

**Error: "Cannot find module"**
- Run `npm install` in the frontend directory
- Delete `node_modules` and run `npm install` again

### Documents not processing

**Check backend logs** for errors. Common issues:
- PDF is corrupted or password-protected
- File too large (increase MAX_UPLOAD_SIZE in .env)

### Voice input not working

- Voice recognition requires HTTPS or localhost
- Only works in Chrome, Edge, and Safari
- Check browser permissions for microphone access

### Can't access from mobile device

- Ensure both devices are on the same WiFi network
- Check firewall settings
- Verify CORS_ORIGINS includes your mobile device IP

## API Documentation

Once the backend is running, visit:
- **Interactive API Docs**: http://localhost:8000/docs
- **Alternative Docs**: http://localhost:8000/redoc

## Data Storage

Your data is stored locally:
- **Database**: `backend/sr20_training.db` (SQLite)
- **Uploaded Files**: `uploads/` directory
- **Vector Database**: `chroma_db/` directory

To backup your data, simply copy these files/directories.

## Security Notes

- Never commit your `.env` file or API keys to version control
- The API key gives access to your Anthropic account
- Keep your uploads directory secure

## Getting Help

If you encounter issues:
1. Check the troubleshooting section above
2. Review the API docs at http://localhost:8000/docs
3. Check backend terminal for error messages
4. Review browser console for frontend errors
