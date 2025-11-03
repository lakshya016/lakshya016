# Testing Guide

This guide will help you test the AAY to MP3 Converter locally and verify it's working correctly.

## Prerequisites

You'll need sample AY files to test. Here's where to get them:

### Download Sample AY Files

1. **Project AY** (Largest collection)
   - URL: https://worldofspectrum.org/projectay/
   - Contains thousands of ZX Spectrum music files
   - Browse by game or composer

2. **Popular Sample Files**
   - Elite - https://worldofspectrum.org/projectay/files/various/Elite.ay
   - Arkanoid - https://worldofspectrum.org/projectay/files/various/Arkanoid.ay
   - R-Type - https://worldofspectrum.org/projectay/files/various/R-Type.ay

3. **Using wget to download**
```bash
mkdir -p test-files
cd test-files
wget https://worldofspectrum.org/projectay/files/various/Elite.ay
wget https://worldofspectrum.org/projectay/files/various/Arkanoid.ay
```

## Local Testing (Docker)

### 1. Start the Service

```bash
# Create .env file
cp .env.example .env
nano .env  # Edit credentials

# Start with Docker Compose
docker-compose up --build
```

### 2. Verify Service is Running

```bash
# Check health endpoint
curl http://localhost:5000/health

# Expected output:
# {"status":"healthy"}
```

### 3. Test via Web Interface

1. Open browser: `http://localhost:5000`
2. Login with credentials from .env:
   - Default: `admin` / `changeme123`
3. Upload a .ay file
4. Click "Convert to MP3"
5. Download the converted file

### 4. Test via API

```bash
# Upload and convert
curl -X POST \
  -u admin:changeme123 \
  -F "file=@test-files/Elite.ay" \
  http://localhost:5000/upload

# Expected response:
# {
#   "success": true,
#   "message": "Conversion successful",
#   "filename": "...",
#   "download_url": "/download/..."
# }
```

### 5. Download Converted File

```bash
# Using the download_url from previous response
curl -u admin:changeme123 \
  -o test-output.mp3 \
  "http://localhost:5000/download/[filename]"
```

### 6. Verify MP3 File

```bash
# Check file type
file test-output.mp3
# Should output: Audio file with ID3 version 2.4.0

# Play the file (if you have mpg123 or similar)
mpg123 test-output.mp3

# Or check with ffprobe
ffprobe test-output.mp3
```

## Local Testing (Python)

### 1. Setup Environment

```bash
# Install system dependencies (Ubuntu/Debian)
sudo apt-get update
sudo apt-get install -y aylet ffmpeg

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install Python dependencies
pip install -r requirements.txt
```

### 2. Configure

```bash
cp .env.example .env
nano .env  # Set credentials
```

### 3. Run Application

```bash
python app.py

# Output should show:
# * Running on http://0.0.0.0:5000
```

### 4. Test

Follow steps 3-6 from Docker testing above.

## Automated Testing

### Quick Test Script

```bash
#!/bin/bash
# quick-test.sh

echo "Testing AAY to MP3 Converter..."

# Health check
echo -n "Health check: "
curl -s http://localhost:5000/health | grep -q "healthy" && echo "✓ PASS" || echo "✗ FAIL"

# Download sample file
if [ ! -f "test-files/Elite.ay" ]; then
    mkdir -p test-files
    wget -q https://worldofspectrum.org/projectay/files/various/Elite.ay -O test-files/Elite.ay
fi

# Test conversion
echo -n "Conversion test: "
RESPONSE=$(curl -s -u admin:changeme123 -F "file=@test-files/Elite.ay" http://localhost:5000/upload)

if echo "$RESPONSE" | grep -q "success"; then
    echo "✓ PASS"

    # Extract download URL
    DOWNLOAD_URL=$(echo "$RESPONSE" | grep -o '"download_url":"[^"]*"' | cut -d'"' -f4)

    # Download converted file
    curl -s -u admin:changeme123 -o test-output.mp3 "http://localhost:5000${DOWNLOAD_URL}"

    # Verify MP3
    if file test-output.mp3 | grep -q "Audio"; then
        echo "✓ MP3 file created successfully"
        echo "  File size: $(ls -lh test-output.mp3 | awk '{print $5}')"
    else
        echo "✗ MP3 file validation failed"
    fi
else
    echo "✗ FAIL"
    echo "Response: $RESPONSE"
fi
```

Run it:
```bash
chmod +x quick-test.sh
./quick-test.sh
```

## Load Testing

### Simple Load Test

```bash
#!/bin/bash
# load-test.sh

echo "Running load test with 10 concurrent conversions..."

for i in {1..10}; do
    (
        curl -s -u admin:changeme123 \
          -F "file=@test-files/Elite.ay" \
          http://localhost:5000/upload > /dev/null
        echo "Request $i completed"
    ) &
done

wait
echo "Load test complete"
```

### Monitor Resources

```bash
# While load testing, monitor Docker resources
docker stats

# Or system resources
htop
```

## Troubleshooting Tests

### Common Issues

1. **"Missing dependencies" error**
```bash
# Docker: Rebuild image
docker-compose build --no-cache

# Local: Install dependencies
sudo apt-get install -y aylet ffmpeg
```

2. **"Connection refused" error**
```bash
# Check if service is running
docker-compose ps
# or
ps aux | grep python

# Check ports
netstat -tulpn | grep 5000
```

3. **"Conversion failed" error**
```bash
# Check logs
docker-compose logs -f

# Test aylet manually
aylet -w test.wav test-files/Elite.ay
```

4. **Authentication error**
```bash
# Verify credentials in .env
cat .env | grep AUTH

# Test with correct credentials
curl -u username:password http://localhost:5000/
```

## Performance Benchmarks

Expected performance on different hardware:

| Hardware | Conversion Time (30s AY file) | Memory Usage |
|----------|------------------------------|--------------|
| 1 CPU, 512MB RAM | ~5-10 seconds | ~150-250MB |
| 1 CPU, 1GB RAM | ~3-7 seconds | ~150-250MB |
| 2 CPU, 2GB RAM | ~2-5 seconds | ~150-250MB |

## Test Checklist

Before deploying to production:

- [ ] Health endpoint returns "healthy"
- [ ] Can login with configured credentials
- [ ] Can upload .ay file via web interface
- [ ] Conversion completes successfully
- [ ] Can download converted MP3
- [ ] MP3 file is valid (plays correctly)
- [ ] Cleanup endpoint works
- [ ] Invalid file types are rejected
- [ ] Large files (>10MB) are rejected
- [ ] Service recovers from conversion errors
- [ ] Docker container restarts automatically
- [ ] Logs are accessible
- [ ] Environment variables are loaded correctly

## Sample Test Files

Here are some good test files from Project AY:

1. **Elite.ay** - Classic space game music
2. **Arkanoid.ay** - Arcade breakout game
3. **R-Type.ay** - Shoot'em up classic
4. **Commando.ay** - Military action game
5. **OutRun.ay** - Racing game soundtrack

Download via:
```bash
BASE_URL="https://worldofspectrum.org/projectay/files/various"
wget "$BASE_URL/Elite.ay"
wget "$BASE_URL/Arkanoid.ay"
wget "$BASE_URL/R-Type.ay"
```

## Next Steps

Once all tests pass:

1. Review security settings
2. Update default credentials
3. Test on target deployment platform
4. Setup monitoring
5. Create backup strategy
6. Deploy to production

---

For issues during testing, check:
- Application logs: `docker-compose logs -f`
- Health endpoint: `curl http://localhost:5000/health`
- Dependencies: `aylet --version` and `ffmpeg -version`
