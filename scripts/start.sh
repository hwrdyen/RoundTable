#!/bin/bash

echo "🚀 Starting RoundTable Psychology Demo..."

# Check if environment files exist
if [ ! -f ".env.local" ]; then
    echo "❌ .env.local not found. Please run setup.sh first."
    exit 1
fi

if [ ! -f "backend/.env" ]; then
    echo "❌ backend/.env not found. Please run setup.sh first."
    exit 1
fi

# Check if GEMINI_API_KEY is set
if ! grep -q "GEMINI_API_KEY=" backend/.env || grep -q "GEMINI_API_KEY=your_gemini_api_key_here" backend/.env; then
    echo "❌ Please set your GEMINI_API_KEY in backend/.env"
    exit 1
fi

echo "✅ Environment check passed"

# Start backend in background
echo "🐍 Starting backend server..."
cd backend
source ../venv/bin/activate
python main.py &
BACKEND_PID=$!
cd ..

# Wait a moment for backend to start
sleep 3

# Check if backend is running
if ! curl -s http://localhost:8000/health > /dev/null; then
    echo "❌ Backend failed to start"
    kill $BACKEND_PID 2>/dev/null
    exit 1
fi

echo "✅ Backend started successfully"

# Start frontend
echo "⚛️  Starting frontend server..."
npm run dev &
FRONTEND_PID=$!

echo ""
echo "🎉 Application started!"
echo ""
echo "Frontend: http://localhost:3000"
echo "Backend:  http://localhost:8000"
echo ""
echo "Press Ctrl+C to stop both services"

# Wait for interrupt signal
trap 'echo ""; echo "🛑 Stopping services..."; kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit 0' INT

# Keep script running
wait 