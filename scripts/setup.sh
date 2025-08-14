#!/bin/bash

echo "🚀 Setting up RoundTable Psychology Demo..."

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo "❌ Node.js is not installed. Please install Node.js 18+ first."
    exit 1
fi

# Check if Python is installed
if ! command -v py &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8+ first."
    exit 1
fi

echo "✅ Prerequisites check passed"

# Install frontend dependencies
echo "📦 Installing frontend dependencies..."
npm install

# Create environment files
echo "🔧 Setting up environment files..."

if [ ! -f .env.local ]; then
    cp env.example .env.local
    echo "✅ Created .env.local (frontend)"
else
    echo "⚠️  .env.local already exists"
fi

# Setup backend
echo "🐍 Setting up backend..."

# Create virtual environment
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "✅ Created Python virtual environment"
fi

# Activate virtual environment
source venv/bin/activate

# Install backend dependencies
echo "📦 Installing backend dependencies..."
pip install -r requirements.txt

# Create backend environment file
if [ ! -f backend/.env ]; then
    cp env.example backend/.env
    echo "✅ Created backend/.env"
else
    echo "⚠️  backend/.env already exists"
fi

echo ""
echo "🎉 Setup complete!"
echo ""
echo "Next steps:"
echo "1. Edit backend/.env and add your GEMINI_API_KEY"
echo "2. Edit .env.local and set NEXT_PUBLIC_BACKEND_URL"
echo "3. Run 'npm run dev' to start the frontend"
echo "4. Run 'cd backend && python main.py' to start the backend"
echo ""
echo "Visit http://localhost:3000 to use the application" 