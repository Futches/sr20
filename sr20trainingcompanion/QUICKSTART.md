# Quick Start Guide

Get up and running in 5 minutes!

## Prerequisites
- Python 3.11+
- Node.js 18+
- Anthropic API key

## Installation

```bash
# 1. Set up environment
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY

# 2. Backend setup
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# 3. Frontend setup (in new terminal)
cd frontend
npm install
```

## Running

**Terminal 1 (Backend):**
```bash
cd backend
source venv/bin/activate
python main.py
```

**Terminal 2 (Frontend):**
```bash
cd frontend
npm start
```

## First Use

1. Open http://localhost:3000
2. Go to "Documents" tab
3. Upload your SR20 POH, checklists, and syllabus
4. Go to "Q&A" tab
5. Ask questions about SR20 systems and procedures!

## Voice Input

Click the 🎤 microphone icon and speak your question. Works in Chrome, Edge, and Safari.

## Mobile Access

Find your computer's IP address and access from phone/tablet:
```
http://YOUR_IP:3000
```

Make sure to update CORS_ORIGINS in .env to include your IP.

## Need Help?

See SETUP.md for detailed instructions and troubleshooting.
