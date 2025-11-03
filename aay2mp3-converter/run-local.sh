#!/bin/bash
# Script to run the converter locally without Docker

echo "🎵 AAY to MP3 Converter - Local Setup"
echo "====================================="

# Check if running in project directory
if [ ! -f "app.py" ]; then
    echo "❌ Error: app.py not found. Please run this script from the project directory."
    exit 1
fi

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "📝 Creating .env file from template..."
    cp .env.example .env
    echo "⚠️  Please edit .env file to set your credentials!"
    echo "   Run: nano .env"
    exit 1
fi

# Check for system dependencies
echo "🔍 Checking system dependencies..."

missing_deps=()

if ! command -v aylet &> /dev/null; then
    missing_deps+=("aylet")
fi

if ! command -v ffmpeg &> /dev/null; then
    missing_deps+=("ffmpeg")
fi

if ! command -v python3 &> /dev/null; then
    missing_deps+=("python3")
fi

if [ ${#missing_deps[@]} -ne 0 ]; then
    echo "❌ Missing dependencies: ${missing_deps[*]}"
    echo ""
    echo "To install on Ubuntu/Debian:"
    echo "  sudo apt-get update"
    echo "  sudo apt-get install -y aylet ffmpeg python3 python3-pip python3-venv"
    exit 1
fi

echo "✅ System dependencies OK"

# Setup virtual environment
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

echo "🔧 Activating virtual environment..."
source venv/bin/activate

echo "📥 Installing Python dependencies..."
pip install -q --upgrade pip
pip install -q -r requirements.txt

echo "✅ Setup complete!"
echo ""
echo "🚀 Starting AAY to MP3 Converter..."
echo "   Access at: http://localhost:5000"
echo "   Press Ctrl+C to stop"
echo ""

python app.py
