# Quick Start Guide

Get the AAY to MP3 Converter running in under 5 minutes!

## 🚀 Fastest Way: Docker Compose

```bash
# 1. Clone and enter directory
cd aay2mp3-converter

# 2. Setup credentials
cp .env.example .env
nano .env  # Change username and password!

# 3. Start the service
./run-docker.sh

# 4. Open browser
open http://localhost:5000
```

That's it! Login with your credentials and start converting.

## 📋 Step-by-Step

### Step 1: Get the Code

If you haven't already:
```bash
git clone <your-repo-url>
cd aay2mp3-converter
```

### Step 2: Configure Authentication

```bash
# Copy example environment file
cp .env.example .env

# Edit the file
nano .env
```

Change these values:
```env
AUTH_USERNAME=your-username-here
AUTH_PASSWORD=your-secure-password-here
FLASK_SECRET_KEY=generate-random-string-here
```

💡 Tip: Generate a secure secret key:
```bash
python3 -c "import secrets; print(secrets.token_hex(32))"
```

### Step 3: Choose Your Method

#### Option A: Docker (Recommended)

```bash
# Make script executable
chmod +x run-docker.sh

# Run
./run-docker.sh
```

#### Option B: Local Python

```bash
# Install system dependencies first
sudo apt-get install -y aylet ffmpeg python3-venv

# Run
chmod +x run-local.sh
./run-local.sh
```

### Step 4: Test It

Open your browser:
```
http://localhost:5000
```

Login with the credentials you set in `.env`

### Step 5: Convert Your First File

1. **Get a sample AY file**
   - Download from: https://worldofspectrum.org/projectay/
   - Or use wget:
   ```bash
   wget https://worldofspectrum.org/projectay/files/various/Elite.ay
   ```

2. **Upload and Convert**
   - Click or drag the .ay file to upload
   - Click "Convert to MP3"
   - Wait a few seconds
   - Download your MP3!

## 🎯 Common Commands

```bash
# Start service (Docker)
docker-compose up -d

# View logs
docker-compose logs -f

# Stop service
docker-compose down

# Restart
docker-compose restart

# Clean up old files
curl -X POST -u username:password http://localhost:5000/cleanup
```

## ✅ Verify Everything Works

```bash
# Run test script
./test-convert.sh

# Or manually check health
curl http://localhost:5000/health
```

Should return:
```json
{"status": "healthy"}
```

## 🌐 Deploy to Cloud

See [DEPLOYMENT.md](DEPLOYMENT.md) for detailed cloud deployment guides.

### Quick Deploy to Fly.io

```bash
# Install flyctl
curl -L https://fly.io/install.sh | sh

# Login and deploy
fly auth login
fly launch
fly secrets set AUTH_USERNAME=admin AUTH_PASSWORD=yourpassword
fly deploy
```

## 🔒 Security Checklist

Before deploying:

- [ ] Changed default username
- [ ] Changed default password to something strong (16+ chars)
- [ ] Generated random FLASK_SECRET_KEY
- [ ] Enabled HTTPS (automatic with Fly.io, Railway, Render)
- [ ] Configured firewall if using VPS

## 📚 More Information

- **Full Documentation**: [README.md](README.md)
- **Deployment Guide**: [DEPLOYMENT.md](DEPLOYMENT.md)
- **Testing Guide**: [TESTING.md](TESTING.md)

## ❓ Troubleshooting

### Can't connect to http://localhost:5000

```bash
# Check if running
docker-compose ps

# Check logs
docker-compose logs
```

### "Missing dependencies" error

```bash
# Rebuild Docker image
docker-compose build --no-cache
docker-compose up -d
```

### Conversion fails

```bash
# Check if aylet and ffmpeg are installed
docker-compose exec aay2mp3 aylet --version
docker-compose exec aay2mp3 ffmpeg -version
```

## 🆘 Need Help?

1. Check the health endpoint: `curl http://localhost:5000/health`
2. View logs: `docker-compose logs -f`
3. Try with a different .ay file
4. Rebuild: `docker-compose build --no-cache`

---

**Next Steps**: Once everything works locally, check out [DEPLOYMENT.md](DEPLOYMENT.md) to deploy to the cloud!
