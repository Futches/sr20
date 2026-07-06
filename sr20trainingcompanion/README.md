# SR20 Training Companion

A web application for Cirrus SR20 transition training, featuring intelligent Q&A over your training materials, training session/milestone tracking, and requirements tracking.

## Features

- Intelligent Q&A system powered by AI, grounded in your uploaded POH, checklists, and syllabus
- Document processing for POH, checklists, syllabus, and lesson notes
- Voice interface for hands-free queries
- Training log for flight sessions and milestones (first solo, stage checks, checkride)
- Training requirements tracker (flight hours, ground school, endorsements)
- Responsive design for iPhone, iPad, and MacBook

## Tech Stack

**Backend:**
- Python 3.11+
- FastAPI for REST API
- ChromaDB for vector search
- SQLite for structured data
- Anthropic Claude API for AI Q&A

**Frontend:**
- React 18+ with TypeScript-free JavaScript
- Tailwind-inspired custom CSS for responsive design
- Web Speech API for voice interface
- Axios for API communication

## Quick Start

### Prerequisites
- Python 3.11 or higher
- Node.js 18 or higher
- Anthropic API key

### Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
cp ../.env.example .env
# Edit .env and add your ANTHROPIC_API_KEY
python main.py
```

Backend runs on http://localhost:8000

### Frontend Setup

```bash
cd frontend
npm install
npm start
```

Frontend runs on http://localhost:3000

## Usage

1. **Upload Documents**: Start by uploading your SR20 POH, checklists, and training syllabus
2. **Ask Questions**: Use text or voice to ask questions like:
   - "What are the V-speeds for the SR20?"
   - "What's the procedure for a CAPS deployment?"
   - "Walk me through the fuel system"
3. **Log Training**: Record training sessions and track milestones toward your checkride
4. **Track Requirements**: Keep tabs on flight hours, ground school, and endorsements

## Project Structure

```
/backend          - FastAPI backend application
/frontend         - React frontend application
/uploads          - Uploaded documents and notes
```

## License

Private project for personal use.
