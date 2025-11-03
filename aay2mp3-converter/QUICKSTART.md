# Quick Start Guide - Dual-Format Audio Converter

Get the converter running in under 5 minutes! Convert both Audible audiobooks and ZX Spectrum chiptunes.

## ⚖️ Legal Reminder

**FOR PERSONAL USE ONLY** - Convert only content you own. Respect creators' rights.

---

## 🚀 Fastest Way: Docker Compose

```bash
# 1. Navigate to directory
cd aay2mp3-converter

# 2. Setup credentials
cp .env.example .env
nano .env  # Change username and password!

# 3. Start the service
docker-compose up -d

# 4. Open browser
open http://localhost:5000
```

Done! Login and start converting.

---

## 📋 Step-by-Step Setup

### Step 1: Get the Code

```bash
cd aay2mp3-converter
```

### Step 2: Configure Authentication

```bash
# Copy example environment file
cp .env.example .env

# Edit the file
nano .env
```

**Important settings to change**:
```env
AUTH_USERNAME=your-username-here
AUTH_PASSWORD=your-secure-password-here
FLASK_SECRET_KEY=generate-random-string-here
MAX_CONTENT_LENGTH=2147483648  # 2GB for audiobooks
```

💡 **Generate secure secret key**:
```bash
python3 -c "import secrets; print(secrets.token_hex(32))"
```

### Step 3: Choose Deployment Method

#### Option A: Docker (Recommended)

```bash
chmod +x run-docker.sh
./run-docker.sh
```

#### Option B: Local Python

```bash
# Install system dependencies first
sudo apt-get install -y ffmpeg aylet python3-venv

# Run
chmod +x run-local.sh
./run-local.sh
```

### Step 4: Access the Converter

Open your browser to:
```
http://localhost:5000
```

Login with credentials from `.env`

---

## 🎵 Your First Conversion

### Converting an Audiobook (.aax)

#### Prerequisites
1. **Get your activation bytes** (one-time setup):
   ```bash
   pip install audible-activator
   audible-activator
   ```
   Save the 8-character code (e.g., `1A2B3C4D`)

   See [ACTIVATION_BYTES_GUIDE.md](ACTIVATION_BYTES_GUIDE.md) for detailed instructions.

2. **Download an audiobook** from your Audible library in AAX format

#### Conversion Steps
1. Select **"Audible"** tab in the interface
2. **Drag and drop** your .aax file (or click to browse)
3. **Enter activation bytes** in the field that appears
4. **Click "Convert to MP3"**
5. Wait (large files may take 10-30 minutes)
6. **Download** your MP3 file

### Converting a Chiptune (.ay)

#### Get Sample Files
```bash
# Download a classic game music file
wget https://worldofspectrum.org/projectay/files/various/Elite.ay
```

Or browse: [Project AY](https://worldofspectrum.org/projectay/)

#### Conversion Steps
1. Select **"Chiptune"** tab in the interface
2. **Drag and drop** your .ay file
3. **Click "Convert to MP3"**
4. Wait (seconds only)
5. **Download** your MP3 file

---

## 🔍 Verify Installation

### Check Health Status

```bash
curl http://localhost:5000/health
```

**Expected output**:
```json
{
  "status": "healthy",
  "supported_formats": {
    "audible": ["aa", "aax", "aaxc"],
    "chiptune": ["ay", "aay"]
  },
  "max_upload_size": "2.00 GB"
}
```

### Run Test Script

```bash
./test-convert.sh
```

---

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

# Rebuild after changes
docker-compose build --no-cache && docker-compose up -d

# Clean up old files via web interface
# Or via API:
curl -X POST -u username:password http://localhost:5000/cleanup
```

---

## 📚 Format-Specific Tips

### Audible Audiobooks

**File sizes**: 50MB - 1200MB
**Conversion time**: 2-30 minutes depending on size
**Quality**: VBR ~140kbps (optimized for speech)

**Tips**:
- Get activation bytes ONCE, use for all your audiobooks
- Be patient with large files (500MB+ can take 15-30 min)
- .aa files (older format) don't need activation bytes
- .aaxc files have limited support (newer encryption)

### ZX Spectrum Chiptunes

**File sizes**: 1KB - 5MB
**Conversion time**: 2-10 seconds
**Quality**: VBR ~190kbps (optimized for music)

**Tips**:
- Project AY has thousands of free legal chiptune files
- Conversions are very fast (seconds)
- Great for testing the converter
- No authentication needed

---

## 🌐 Deploy to Cloud

### Fly.io (Easiest - ~$2-5/month)

```bash
# Install flyctl
curl -L https://fly.io/install.sh | sh

# Login and deploy
fly auth login
fly launch
fly secrets set AUTH_USERNAME=admin AUTH_PASSWORD=yourpassword
fly deploy
```

### Railway ($5 free credit)

1. Push code to GitHub
2. Import to Railway
3. Set environment variables in dashboard
4. Auto-deploys

### More Options

See [DEPLOYMENT.md](DEPLOYMENT.md) for:
- DigitalOcean
- AWS Lightsail
- Render
- Generic VPS

---

## 🔒 Security Checklist

Before deploying to production:

- [ ] Changed `AUTH_USERNAME` from default
- [ ] Changed `AUTH_PASSWORD` to strong password (16+ chars)
- [ ] Generated random `FLASK_SECRET_KEY`
- [ ] Enabled HTTPS (automatic on most cloud platforms)
- [ ] Reviewed firewall rules (if using VPS)
- [ ] Secured activation bytes (treat like passwords)

---

## ❗ Troubleshooting

### Can't connect to http://localhost:5000

```bash
# Check if running
docker-compose ps

# Check logs
docker-compose logs

# Check port
netstat -tulpn | grep 5000
```

### "Missing dependencies" error

```bash
# Rebuild Docker image
docker-compose build --no-cache
docker-compose up -d

# Or for local install:
sudo apt-get install -y ffmpeg aylet
```

### Conversion fails

```bash
# Check dependencies
docker-compose exec aay2mp3 ffmpeg -version
docker-compose exec aay2mp3 aylet --version

# Check health
curl http://localhost:5000/health
```

### "Invalid activation bytes" for Audible

- Must be exactly 8 hex characters
- Try uppercase (e.g., `1A2B3C4D`)
- Re-run `audible-activator` if needed
- See [ACTIVATION_BYTES_GUIDE.md](ACTIVATION_BYTES_GUIDE.md)

---

## 📖 Documentation

- **[README.md](README.md)** - Complete feature documentation & legal info
- **[ACTIVATION_BYTES_GUIDE.md](ACTIVATION_BYTES_GUIDE.md)** - How to get Audible activation bytes
- **[DEPLOYMENT.md](DEPLOYMENT.md)** - Deploy to 7+ cloud platforms
- **[TESTING.md](TESTING.md)** - Comprehensive testing guide

---

## 🎯 Next Steps

Once working locally:

1. **Test with both formats** - Try an audiobook and a chiptune file
2. **Review security** - Ensure credentials are secure
3. **Choose cloud platform** - See [DEPLOYMENT.md](DEPLOYMENT.md)
4. **Setup HTTPS** - Automatic on most platforms
5. **Configure monitoring** - Use `/health` endpoint
6. **Regular cleanup** - Use cleanup button periodically

---

## 🆘 Get Help

### Check These First

1. **Health endpoint**: `curl http://localhost:5000/health`
2. **Logs**: `docker-compose logs -f`
3. **Dependencies**: Ensure ffmpeg and aylet installed
4. **Permissions**: Check file/folder permissions
5. **Firewall**: Ensure port 5000 is open

### Common Issues

| Issue | Solution |
|-------|----------|
| Can't access web interface | Check if service is running: `docker-compose ps` |
| Missing dependencies | Rebuild: `docker-compose build --no-cache` |
| Upload fails | Check file size (<2GB) and format |
| Activation bytes rejected | Verify format: 8 hex characters |
| Conversion times out | Increase `AUDIBLE_TIMEOUT` in `.env` |

---

## 📊 Quick Reference Card

```
┌─────────────────────────────────────────────────┐
│ DUAL-FORMAT AUDIO CONVERTER                     │
├─────────────────────────────────────────────────┤
│ Access: http://localhost:5000                   │
│ Health: http://localhost:5000/health            │
│                                                  │
│ Formats Supported:                               │
│  📚 Audible: .aa .aax .aaxc                     │
│  🎮 Chiptune: .ay .aay                          │
│                                                  │
│ Max File Size: 2GB                               │
│ Output Format: MP3                               │
│                                                  │
│ Audible: Needs activation bytes for .aax        │
│ Chiptune: No authentication needed              │
│                                                  │
│ Quick Start:                                     │
│  docker-compose up -d                           │
│  open http://localhost:5000                     │
└─────────────────────────────────────────────────┘
```

---

**Ready?** Run `./run-docker.sh` or `./run-local.sh` and start converting! 🎵

**Remember**: For personal use only. Convert content you own. Respect creators. ⚖️
