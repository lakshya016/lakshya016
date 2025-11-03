#!/bin/bash
# Script to run the converter using Docker Compose

echo "🐳 AAY to MP3 Converter - Docker Setup"
echo "======================================"

# Check if docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    echo "   Visit: https://docs.docker.com/get-docker/"
    exit 1
fi

# Check if docker-compose is installed
if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null 2>&1; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    echo "   Visit: https://docs.docker.com/compose/install/"
    exit 1
fi

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "📝 Creating .env file from template..."
    cp .env.example .env
    echo "⚠️  Please edit .env file to set your credentials!"
    echo "   Run: nano .env"
    echo ""
    read -p "Continue with default credentials? (not recommended) [y/N]: " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# Create required directories
mkdir -p uploads output

# Build and start
echo "🔨 Building Docker image..."
docker-compose build

echo "🚀 Starting container..."
docker-compose up -d

echo ""
echo "✅ Container started!"
echo ""
echo "📊 Status:"
docker-compose ps

echo ""
echo "🌐 Access the converter at: http://localhost:5000"
echo ""
echo "📝 Useful commands:"
echo "   View logs:        docker-compose logs -f"
echo "   Stop container:   docker-compose down"
echo "   Restart:          docker-compose restart"
echo "   Rebuild:          docker-compose build --no-cache"
echo ""
echo "🔍 Checking health..."
sleep 5
curl -s http://localhost:5000/health | python3 -m json.tool 2>/dev/null || echo "Service starting..."
