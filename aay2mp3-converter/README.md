# 🎵 Dual-Format Audio Converter

A self-hosted web service for converting **Audible audiobooks** AND **ZX Spectrum chiptune** music files to MP3 format. Designed for personal use with built-in authentication, optimized for low-powered cloud instances.

## ⚖️ Legal & Ethical Notice - PLEASE READ

**This tool is for PERSONAL USE ONLY.** You must:

- ✅ Own all content you convert (purchased audiobooks, legally obtained chiptune files)
- ✅ Convert only for personal archival and playback purposes
- ✅ Respect authors, publishers, and content creators' rights
- ❌ NOT distribute converted files
- ❌ NOT circumvent DRM for piracy or copyright infringement
- ❌ NOT use for commercial purposes

**DRM removal is legal ONLY when:**
- You own the original content
- You're converting for format-shifting (personal device compatibility)
- You're creating a personal backup

**When in doubt, consult your local copyright laws.**

---

## Features

### Core Features
- 🔐 **HTTP Basic Authentication** - Secure access control
- 🎨 **Modern Web Interface** - Intuitive drag-and-drop file upload
- 🔄 **Dual Conversion Pipelines** - Automatic format detection
- 📚 **Large File Support** - Handles audiobooks up to 2GB
- 🎮 **Chiptune Support** - ZX Spectrum .ay/.aay files
- 📊 **Health Monitoring** - Built-in health check endpoint
- 🗑️ **File Management** - Automatic cleanup functionality
- ⚡ **Lightweight** - Runs on 512MB RAM instances

### Supported Formats

#### Audible Audiobooks
- **.aa** - Audible Format 4 (older, no DRM)
- **.aax** - Audible Enhanced (requires activation bytes)
- **.aaxc** - Audible Format (experimental, limited support)

#### ZX Spectrum Chiptunes
- **.ay** - AY-3-8910 sound chip music
- **.aay** - Alternative chiptune format

---

## Quick Start

### Prerequisites

- Docker & Docker Compose (recommended) OR
- Python 3.11+ with ffmpeg and aylet installed

### Option 1: Docker Compose (Recommended)

```bash
cd aay2mp3-converter

# Setup credentials
cp .env.example .env
nano .env  # Change AUTH_USERNAME and AUTH_PASSWORD!

# Start the service
docker-compose up -d

# Access at http://localhost:5000
```

### Option 2: Local Python

```bash
# Install system dependencies (Ubuntu/Debian)
sudo apt-get install -y ffmpeg aylet python3-venv

# Setup and run
./run-local.sh
```

---

## Getting Your Audible Activation Bytes

**Activation bytes** are needed to convert .aax files. This is NOT piracy - it's using your own account credentials to convert your own purchased books.

### Method 1: Using audible-activator

```bash
# Install
pip install audible-activator

# Get your activation bytes
audible-activator
# Follow prompts, login with your Audible account
# Note the 8-character hex code (e.g., 1A2B3C4D)
```

### Method 2: Using audible-cli

```bash
# Install
pip install audible-cli

# Authenticate
audible quickstart

# Get activation bytes
audible activation-bytes
```

### Method 3: From GitHub Repos

Visit these tools:
- [inAudible-NG/audible-activator](https://github.com/inAudible-NG/audible-activator)
- [mkb79/audible-cli](https://github.com/mkb79/audible-cli)

**Important**: Your activation bytes are unique to YOUR Audible account. Keep them private!

---

## Usage Guide

### Converting Audible Audiobooks

1. **Get your activation bytes** (see above) - only needed once
2. **Upload your .aax file** via the web interface
3. **Enter your activation bytes** when prompted
4. **Click "Convert to MP3"** - large files may take 5-30 minutes
5. **Download** your MP3 file

**Note**: .aa files (older format) don't require activation bytes and convert faster.

### Converting Chiptune Files

1. **Upload your .ay or .aay file**
2. **Click "Convert to MP3"** - converts in seconds
3. **Download** your MP3 file

**Where to find chiptune files**:
- [Project AY](https://worldofspectrum.org/projectay/) - Largest collection
- [ZX Art Music](https://zxart.ee/eng/music/)

---

## Configuration

All settings are in `.env`:

```env
# Authentication
AUTH_USERNAME=your-secure-username
AUTH_PASSWORD=your-strong-password

# File Upload Limits
MAX_CONTENT_LENGTH=2147483648  # 2GB for audiobooks

# Conversion Timeouts
CHIPTUNE_TIMEOUT=120    # 2 minutes
AUDIBLE_TIMEOUT=3600    # 1 hour (for large audiobooks)
```

---

## API Endpoints

| Endpoint | Method | Auth | Description |
|----------|--------|------|-------------|
| `/` | GET | Required | Main upload interface |
| `/upload` | POST | Required | Upload and convert file |
| `/download/<filename>` | GET | Required | Download converted MP3 |
| `/cleanup` | POST | Required | Delete all converted files |
| `/health` | GET | Public | Health check with supported formats |

### Health Check Example

```bash
curl http://localhost:5000/health
```

Response:
```json
{
  "status": "healthy",
  "supported_formats": {
    "audible": ["aa", "aax", "aaxc"],
    "chiptune": ["ay", "aay"]
  },
  "max_upload_size": "2.00 GB",
  "timeouts": {
    "chiptune": "120s",
    "audible": "3600s"
  }
}
```

---

## Deployment

### Deploy to Fly.io (Recommended - $2-5/month)

```bash
fly launch
fly secrets set AUTH_USERNAME=admin AUTH_PASSWORD=yourpassword
fly deploy
```

### Deploy to Railway ($5 free credit)

1. Push to GitHub
2. Import to Railway
3. Set environment variables
4. Deploy automatically

### Deploy to VPS (Any Provider)

```bash
# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sh get-docker.sh

# Clone and deploy
git clone <your-repo>
cd aay2mp3-converter
cp .env.example .env
nano .env  # Configure
docker-compose up -d
```

See [DEPLOYMENT.md](DEPLOYMENT.md) for detailed cloud deployment guides.

---

## Performance & Resource Usage

### Typical Conversion Times

| File Type | Size | Time | CPU Usage |
|-----------|------|------|-----------|
| Chiptune (.ay) | 10KB-5MB | 2-10 sec | Low |
| Audiobook (.aax) | 100MB | 1-3 min | Medium |
| Audiobook (.aax) | 500MB | 5-15 min | Medium |
| Audiobook (.aax) | 1200MB | 15-30 min | Medium |

### Server Requirements

| Deployment | RAM | CPU | Storage | Monthly Cost |
|------------|-----|-----|---------|--------------|
| Minimum | 512MB | 1 shared | 1GB | $2-4 |
| Recommended | 1GB | 1 | 5GB | $4-6 |
| Optimal | 2GB | 2 | 10GB | $10-12 |

---

## Technical Details

### Conversion Pipelines

#### Audible (.aax) → MP3
```
Input: .aax file + activation bytes
↓
ffmpeg -activation_bytes XXXXXXXX -i input.aax
↓
Decode DRM-protected audio stream
↓
Encode to MP3 (VBR quality 4, ~140kbps for speech)
↓
Output: .mp3 file
```

#### Chiptune (.ay) → MP3
```
Input: .ay/.aay file
↓
aylet -w output.wav input.ay
↓
Render ZX Spectrum AY-3-8910 chip audio to WAV
↓
ffmpeg -i output.wav -codec:a libmp3lame -qscale:a 2
↓
Encode to MP3 (VBR quality 2, ~190kbps for music)
↓
Output: .mp3 file
```

### Dependencies

- **ffmpeg** - Audio conversion with built-in AAX support
- **aylet** - ZX Spectrum AY chip emulator
- **Flask** - Web framework
- **Flask-HTTPAuth** - Authentication

---

## Troubleshooting

### "Invalid activation bytes" error

- **Verify format**: Must be exactly 8 hex characters (0-9, A-F)
- **Check account**: Must be from YOUR Audible account
- **Try re-obtaining**: Use audible-activator or audible-cli again

### "Conversion timed out" error

- **Increase timeout**: Edit `AUDIBLE_TIMEOUT` in `.env`
- **Check file**: Ensure file isn't corrupted
- **Server resources**: May need more RAM/CPU

### ".aaxc files not supported" error

AAXC is Audible's newest format with per-book encryption. Current limitations:
- Requires voucher files unique to each book
- More complex than activation bytes
- Limited ffmpeg support

**Workaround**: Use Audible app to download .aax format instead if available.

### Chiptune conversion fails

- **Install aylet**: `sudo apt-get install aylet`
- **Check file**: Ensure it's a valid .ay/.aay file
- **Try different file**: Some malformed files may fail

---

## Security Best Practices

1. ✅ **Change default credentials** immediately
2. ✅ **Use strong passwords** (16+ characters, mixed case, numbers, symbols)
3. ✅ **Enable HTTPS** (automatic on Fly.io, Railway, Render)
4. ✅ **Keep activation bytes private** (treat like passwords)
5. ✅ **Regular updates** - keep Docker images updated
6. ✅ **Firewall configuration** - only expose necessary ports
7. ✅ **Monitor logs** - check for unusual activity

---

## Development

### Running Tests

```bash
# Health check
curl http://localhost:5000/health

# Test with sample files
./test-convert.sh
```

### Project Structure

```
aay2mp3-converter/
├── app.py                  # Main Flask application
├── templates/
│   └── index.html         # Web interface
├── Dockerfile             # Container configuration
├── docker-compose.yml     # Easy deployment
├── requirements.txt       # Python dependencies
├── .env.example          # Configuration template
├── README.md             # This file
├── DEPLOYMENT.md         # Cloud deployment guides
└── TESTING.md            # Testing instructions
```

---

## References & Credits

### Audible Conversion Tools
- [KrumpetPirate/AAXtoMP3](https://github.com/KrumpetPirate/AAXtoMP3)
- [mkb79/audible-cli](https://github.com/mkb79/audible-cli)
- [inAudible-NG/audible-activator](https://github.com/inAudible-NG/audible-activator)

### Chiptune Tools
- [aylet](http://rus.members.beeb.net/aylet.html) - ZX Spectrum AY player
- [Project AY](https://worldofspectrum.org/projectay/) - Music archive

### Audio Processing
- [FFmpeg](https://ffmpeg.org/) - Universal audio/video converter

---

## FAQ

**Q: Is this legal?**
A: Yes, when used for personal format-shifting of content you own. Check your local laws.

**Q: Will my Audible account be banned?**
A: No. You're using official API methods to get your own activation bytes.

**Q: Can I convert Audible files without activation bytes?**
A: Only .aa files (older format). .aax and .aaxc require authentication.

**Q: Where do activation bytes come from?**
A: They're derived from your Audible account credentials using official methods.

**Q: Can I share my activation bytes?**
A: No! They're unique to your account. Sharing could compromise security.

**Q: Can I convert audiobooks from other services?**
A: This tool is specifically for Audible (.aa/.aax) and ZX Spectrum (.ay/.aay) formats.

**Q: How do I get chiptune files?**
A: Visit [Project AY](https://worldofspectrum.org/projectay/) for thousands of legal, free chiptune music files.

**Q: Can I convert multiple files at once?**
A: Currently no, but you can queue conversions by uploading one after another.

**Q: Why is my audiobook conversion so slow?**
A: Large files (500MB-1GB+) can take 15-30 minutes. This is normal for lossless→lossy conversion.

---

## License

MIT License - See [LICENSE](LICENSE) for details.

**Important**: This license covers the converter software only, NOT the content you convert. You are responsible for ensuring you have legal rights to convert any content.

---

## Contributing

Improvements welcome! Please ensure:
- Code maintains legal/ethical use focus
- Documentation is clear about personal use only
- No features that facilitate piracy
- Respect for content creators' rights

---

## Support & Issues

- **Health Check**: Visit `/health` endpoint
- **Logs**: `docker-compose logs -f`
- **Test Files**: Use [Project AY](https://worldofspectrum.org/projectay/) for chiptune samples
- **Activation Bytes**: Use official tools linked above

---

**Remember**: This tool respects content creators. Use responsibly and legally. 🎵

**Made for personal archival and format-shifting purposes.**
