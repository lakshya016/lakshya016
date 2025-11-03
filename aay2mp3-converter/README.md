# 🎵 AAY to MP3 Converter

A self-hosted web service for converting ZX Spectrum AY music files to MP3 format. Designed to run on low-powered cloud instances with built-in authentication.

## Features

- 🔐 **HTTP Basic Authentication** - Secure access to your converter
- 🎶 **AY/AAY to MP3 Conversion** - Convert ZX Spectrum music files
- 🚀 **Lightweight** - Optimized for low-powered instances
- 🐳 **Docker Support** - Easy deployment with Docker and Docker Compose
- 🎨 **Modern UI** - Clean, responsive web interface
- 📦 **File Management** - Built-in cleanup for old conversions
- ❤️ **Health Checks** - Monitoring endpoint for deployment platforms

## What are AY files?

AY files are music files from ZX Spectrum and Amstrad CPC games. They contain compiled Z80 code that plays music through the AY-3-8910/AY-3-8912 sound chip. This converter allows you to convert these retro game music files to modern MP3 format.

## Quick Start

### Option 1: Docker Compose (Recommended)

1. **Clone or create the project directory**

```bash
cd aay2mp3-converter
```

2. **Create environment file**

```bash
cp .env.example .env
```

3. **Edit `.env` and set your credentials**

```bash
AUTH_USERNAME=your-username
AUTH_PASSWORD=your-secure-password
FLASK_SECRET_KEY=your-random-secret-key
```

4. **Start the service**

```bash
docker-compose up -d
```

5. **Access the service**

Open your browser and navigate to `http://localhost:5000`

### Option 2: Docker

```bash
# Build the image
docker build -t aay2mp3-converter .

# Run the container
docker run -d \
  -p 5000:5000 \
  -e AUTH_USERNAME=admin \
  -e AUTH_PASSWORD=yourpassword \
  -v $(pwd)/uploads:/app/uploads \
  -v $(pwd)/output:/app/output \
  --name aay2mp3 \
  aay2mp3-converter
```

### Option 3: Local Installation (Linux/Debian-based)

1. **Install system dependencies**

```bash
sudo apt-get update
sudo apt-get install -y aylet ffmpeg python3 python3-pip python3-venv
```

2. **Create virtual environment**

```bash
python3 -m venv venv
source venv/bin/activate
```

3. **Install Python dependencies**

```bash
pip install -r requirements.txt
```

4. **Create `.env` file**

```bash
cp .env.example .env
# Edit .env with your credentials
```

5. **Run the application**

```bash
python app.py
```

## Usage

1. **Access the web interface** at `http://localhost:5000` (or your server's IP)
2. **Login** with your configured username and password
3. **Upload** an .ay or .aay file (max 10MB)
4. **Click "Convert to MP3"** and wait for the conversion
5. **Download** your converted MP3 file

## Configuration

All configuration is done via environment variables in the `.env` file:

| Variable | Description | Default |
|----------|-------------|---------|
| `AUTH_USERNAME` | Login username | `admin` |
| `AUTH_PASSWORD` | Login password | `changeme123` |
| `FLASK_SECRET_KEY` | Flask secret key for sessions | `dev-secret-key...` |
| `HOST` | Server host | `0.0.0.0` |
| `PORT` | Server port | `5000` |
| `MAX_CONTENT_LENGTH` | Max upload size in bytes | `10485760` (10MB) |

⚠️ **Important**: Change the default password before deploying to production!

## API Endpoints

- `GET /` - Main upload interface (requires auth)
- `POST /upload` - Upload and convert file (requires auth)
- `GET /download/<filename>` - Download converted file (requires auth)
- `POST /cleanup` - Delete all converted files (requires auth)
- `GET /health` - Health check endpoint (no auth)

## Deployment

### Deploy to Cloud (General)

1. **Provision a small VPS** (1 CPU, 512MB-1GB RAM is sufficient)
2. **Install Docker and Docker Compose**
3. **Clone this repository**
4. **Configure your `.env` file**
5. **Run `docker-compose up -d`**
6. **Optional**: Setup reverse proxy (nginx/caddy) with HTTPS

### Deploy to Fly.io

```bash
# Install flyctl
curl -L https://fly.io/install.sh | sh

# Login
fly auth login

# Create app
fly launch

# Set secrets
fly secrets set AUTH_USERNAME=your-username
fly secrets set AUTH_PASSWORD=your-password
fly secrets set FLASK_SECRET_KEY=your-secret-key

# Deploy
fly deploy
```

### Deploy to Railway

1. Create new project on Railway
2. Connect this repository
3. Set environment variables in Railway dashboard
4. Deploy automatically

### Deploy to DigitalOcean App Platform

1. Create new app from this repository
2. Set environment variables
3. Deploy

## File Management

The converter stores uploaded files temporarily and keeps converted MP3s in the output folder. Use the "Clean Up Old Files" button in the web interface to delete all converted files, or use the cleanup endpoint:

```bash
curl -X POST http://localhost:5000/cleanup -u username:password
```

## Health Monitoring

Check if the service is healthy:

```bash
curl http://localhost:5000/health
```

Response:
```json
{"status": "healthy"}
```

## Troubleshooting

### Missing Dependencies Error

If you see "Missing dependencies: aylet, ffmpeg" in the health check:

```bash
# For Ubuntu/Debian
sudo apt-get install aylet ffmpeg

# For Docker, rebuild the image
docker-compose build --no-cache
```

### Permission Errors

Ensure the uploads and output directories are writable:

```bash
chmod -R 755 uploads output
```

### Conversion Timeout

For very long AY files, you may need to increase the timeout in `app.py:92` and `app.py:104`

## Security Recommendations

1. **Change default credentials** immediately
2. **Use strong passwords** (at least 16 characters)
3. **Enable HTTPS** using a reverse proxy (nginx, caddy)
4. **Implement rate limiting** for production use
5. **Regular updates** - Keep dependencies updated
6. **Firewall rules** - Only expose necessary ports
7. **Use secrets management** for cloud deployments

## Technical Details

### Conversion Process

1. User uploads .ay or .aay file
2. Server saves file temporarily
3. `aylet` converts AY → WAV
4. `ffmpeg` converts WAV → MP3 (quality level 2)
5. Temporary files are cleaned up
6. User downloads MP3

### Resource Usage

- **Memory**: ~50-100MB idle, ~200-300MB during conversion
- **CPU**: Minimal idle, moderate during conversion
- **Disk**: Only for temporary files and converted outputs
- **Bandwidth**: Depends on usage, minimal overhead

### Dependencies

- **Python 3.11+**
- **Flask** - Web framework
- **Flask-HTTPAuth** - Authentication
- **aylet** - AY file player/converter
- **ffmpeg** - Audio conversion

## Finding AY Files

- [Project AY](https://worldofspectrum.org/projectay/) - Large collection of AY files
- [ZX Spectrum Music](https://zxart.ee/eng/music/) - ZX music archive
- Various retro gaming sites and archives

## License

MIT License - Feel free to use and modify for personal use.

## Contributing

This is a personal self-hosted tool, but improvements are welcome:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## Support

For issues or questions:
- Check the troubleshooting section
- Review logs: `docker-compose logs -f`
- Check health endpoint: `/health`

## Changelog

### v1.0.0 (Initial Release)
- Basic AY to MP3 conversion
- HTTP Basic Authentication
- Docker support
- Web interface
- File cleanup functionality
- Health check endpoint

---

Made with ❤️ for retro gaming music enthusiasts
