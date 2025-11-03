#!/bin/bash
# Test script to verify conversion works

echo "🧪 Testing AAY to MP3 Converter"
echo "==============================="

# Check if service is running
echo "🔍 Checking if service is running..."

if ! curl -s http://localhost:5000/health > /dev/null 2>&1; then
    echo "❌ Service is not running at http://localhost:5000"
    echo "   Please start the service first:"
    echo "   - Local: ./run-local.sh"
    echo "   - Docker: ./run-docker.sh"
    exit 1
fi

echo "✅ Service is running"

# Check health
echo "🏥 Health check..."
HEALTH=$(curl -s http://localhost:5000/health)
echo "   Response: $HEALTH"

if echo "$HEALTH" | grep -q "healthy"; then
    echo "✅ Service is healthy"
else
    echo "⚠️  Service health check failed"
    echo "   This might mean aylet or ffmpeg are not installed"
fi

echo ""
echo "📝 Manual testing instructions:"
echo ""
echo "1. Open http://localhost:5000 in your browser"
echo "2. Login with credentials from .env file"
echo "3. Download a test .ay file from:"
echo "   https://worldofspectrum.org/projectay/"
echo "4. Upload the file and test conversion"
echo ""
echo "🔐 Default credentials (if not changed):"
echo "   Username: admin"
echo "   Password: changeme123"
echo ""
echo "📊 To view logs:"
echo "   Docker: docker-compose logs -f"
echo "   Local:  Check terminal output"
