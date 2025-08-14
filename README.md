# RoundTable Psychology Demo

A multi-agent AI psychology advice platform featuring three specialized AI counselors with distinct perspectives and personalities.

## 🎯 Overview

This application demonstrates multi-agent AI orchestration where users can receive advice from three different AI agents, each with a unique approach to psychological support:

- **Empathy Ellie** - Warm, emotionally validating responses
- **Dr. Logic** - Analytical, thought-reframing advice
- **Coach Alex** - Action-oriented, motivational guidance

## ✨ Features

### Multi-Agent Modes

- **Parallel Mode**: All agents respond independently to user queries
- **Roundtable Mode**: Agents discuss internally before providing coordinated responses

### User Experience

- Modern, responsive chat interface with smooth animations
- Real-time typing indicators and message animations
- Session persistence for conversation continuity
- Distinct visual identities for each agent

### Technical Features

- Asynchronous API calls with retry logic
- Comprehensive error handling and fallback responses
- Session management with automatic cleanup
- Rate limiting and API quota management

## 🏗️ Architecture

```
Frontend (Next.js + Tailwind + Framer Motion)
    ↓ HTTPS
Backend (FastAPI + Python)
    ↓
Multi-Agent Orchestration
    ↓
Gemini API (Google Generative AI)
```

## 🚀 Quick Start

### Prerequisites

- Node.js 18+ and npm
- Python 3.8+
- Gemini API key from Google AI Studio

### 1. Clone and Setup

```bash
git clone <repository-url>
cd RoundTable
```

### 2. Frontend Setup

```bash
# Install dependencies
npm install

# Set environment variables
cp env.example .env.local
# Edit .env.local with your backend URL
```

### 3. Backend Setup

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set environment variables
cp env.example .env
# Edit .env with your Gemini API key
```

### 4. Run the Application

```bash
# Terminal 1: Start backend
cd backend
python main.py

# Terminal 2: Start frontend
npm run dev
```

Visit `http://localhost:3000` to use the application.

## 🔧 Configuration

### Environment Variables

#### Backend (.env)

```bash
GEMINI_API_KEY=your_gemini_api_key_here
BACKEND_HOST=0.0.0.0
BACKEND_PORT=8000
MAX_SESSIONS=100
SESSION_TIMEOUT_HOURS=24
LOG_LEVEL=INFO
```

#### Frontend (.env.local)

```bash
NEXT_PUBLIC_BACKEND_URL=http://localhost:8000
```

## 🎨 Agent Personalities

### Empathy Ellie

- **Focus**: Emotional validation and support
- **Style**: Warm, nurturing, understanding
- **Color**: Pink/empathy theme
- **Icon**: Heart

### Dr. Logic

- **Focus**: Analytical insights and perspective reframing
- **Style**: Calm, rational, evidence-based
- **Color**: Green/logic theme
- **Icon**: Brain

### Coach Alex

- **Focus**: Action-oriented solutions and motivation
- **Style**: Energetic, encouraging, goal-focused
- **Color**: Orange/coach theme
- **Icon**: Target

## 🛡️ Risk Mitigation

### API Limitations

- **Rate Limiting**: Implemented retry logic with exponential backoff
- **Quota Management**: Graceful fallback responses when API limits are reached
- **Error Handling**: Comprehensive error catching with user-friendly messages

### Performance

- **Response Time**: Target under 8 seconds per turn
- **Concurrent Sessions**: Support for 10+ simultaneous users
- **Memory Management**: Automatic session cleanup and memory limits

### Security

- **API Key Protection**: Environment variables only, never exposed in frontend
- **Input Validation**: Sanitized user inputs and response cleaning
- **CORS Configuration**: Proper cross-origin request handling

## 🚀 Deployment

### Frontend (Vercel)

```bash
npm run build
# Deploy to Vercel with environment variables
```

### Backend (Railway/Render)

```bash
# Set environment variables in deployment platform
# Deploy backend directory
```

## 📊 API Endpoints

### POST /chat

Send a message and receive responses from all agents.

**Request:**

```json
{
  "message": "I feel stressed at work and can't keep up.",
  "mode": "parallel"
}
```

**Response:**

```json
{
  "responses": [
    {
      "agent": "Empathy Ellie",
      "text": "That sounds really overwhelming..."
    },
    {
      "agent": "Dr. Logic",
      "text": "Let's identify the patterns..."
    },
    {
      "agent": "Coach Alex",
      "text": "Here's what you can do right now..."
    }
  ],
  "session_id": "uuid-here"
}
```

### GET /health

Check API health status.

### GET /sessions/{session_id}

Retrieve conversation history for a session.

## 🔍 Monitoring

The application includes comprehensive logging for:

- API call success/failure rates
- Response generation times
- Session management statistics
- Error tracking and debugging

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📝 License

This project is for demonstration purposes. Please ensure compliance with Google's Gemini API terms of service.

## ⚠️ Disclaimer

This application is for educational and demonstration purposes only. It is not intended to provide professional psychological advice or therapeutic services. For mental health support, please consult with qualified professionals.
