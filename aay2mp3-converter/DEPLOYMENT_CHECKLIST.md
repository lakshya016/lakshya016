# Deployment Checklist

Use this checklist to ensure your converter is ready for local testing and cloud deployment.

## ✅ Pre-Deployment Checklist

### Code Readiness
- [x] All dependencies are in `requirements.txt`
- [x] Dockerfile is optimized for low-powered instances
- [x] Health check endpoint works without external dependencies
- [x] All routes are protected with authentication (except `/health`)
- [x] File upload limits are properly configured (2GB)
- [x] Scripts are executable (`run-local.sh`, `run-docker.sh`, `test-convert.sh`)

### Authentication Setup
- [ ] Created `.env` file from `.env.example`
- [ ] Changed `AUTH_USERNAME` from default `admin`
- [ ] Changed `AUTH_PASSWORD` to strong password (16+ characters)
- [ ] Generated secure `FLASK_SECRET_KEY` (32+ character random string)
- [ ] Verified credentials are not committed to git (`.env` in `.gitignore`)

### Local Testing
- [ ] Tested health endpoint: `curl http://localhost:5000/health`
- [ ] Tested web interface login
- [ ] Tested file upload (test with small .ay file first)
- [ ] Tested conversion (chiptune files convert quickly)
- [ ] Tested file download
- [ ] Tested cleanup functionality

### Cloud Deployment Preparation
- [ ] Chosen cloud platform (Fly.io recommended for low cost)
- [ ] Created account on chosen platform
- [ ] Verified payment method (if required)
- [ ] Read platform-specific deployment guide in `DEPLOYMENT.md`

## 🚀 Quick Local Test

```bash
# 1. Setup environment
cd aay2mp3-converter
cp .env.example .env
nano .env  # Change credentials!

# 2. Test with Docker (recommended)
./run-docker.sh

# 3. Verify it's working
curl http://localhost:5000/health
./test-convert.sh

# 4. Open browser
# http://localhost:5000
# Login with credentials from .env
```

## ☁️ Cloud Deployment Steps

### Fly.io (Recommended - $2-5/month)

```bash
# 1. Install flyctl
curl -L https://fly.io/install.sh | sh

# 2. Login
fly auth login

# 3. Deploy (from project directory)
fly launch  # Follow prompts, use existing fly.toml

# 4. Set secrets (IMPORTANT!)
fly secrets set AUTH_USERNAME=your-secure-username
fly secrets set AUTH_PASSWORD=your-strong-password
fly secrets set FLASK_SECRET_KEY=$(openssl rand -hex 32)

# 5. Deploy
fly deploy

# 6. Open
fly open
```

**Note**: Fly.io memory is set to 512MB in `fly.toml` - sufficient for most conversions.

### Railway ($5 free credit)

1. Push code to GitHub
2. Create new project on Railway
3. Connect GitHub repository
4. Set environment variables:
   - `AUTH_USERNAME`
   - `AUTH_PASSWORD`
   - `FLASK_SECRET_KEY`
5. Deploy automatically

### Other Platforms

See `DEPLOYMENT.md` for detailed guides for:
- DigitalOcean
- AWS Lightsail
- Render
- Generic VPS

## 🔒 Security Checklist

Before going live:

- [ ] Changed all default credentials
- [ ] Used strong password (16+ chars, mixed case, numbers, symbols)
- [ ] Generated random `FLASK_SECRET_KEY`
- [ ] HTTPS enabled (automatic on most platforms)
- [ ] Firewall configured (if using VPS)
- [ ] `.env` file not committed to git
- [ ] Secrets stored securely (environment variables or platform secrets)
- [ ] Regular cleanup scheduled (optional but recommended)

## 📊 Post-Deployment Verification

After deployment:

```bash
# 1. Health check
curl https://your-domain.com/health

# 2. Test login
# Open browser, login with credentials

# 3. Test conversion
# Upload a small test file (.ay chiptune works well)

# 4. Monitor logs
# Fly.io: fly logs
# Railway: View in dashboard
# Docker: docker-compose logs -f
```

## 🐛 Troubleshooting

### Service won't start
- Check logs: `docker-compose logs` or platform logs
- Verify dependencies: `ffmpeg` and `aylet` installed
- Check memory: Increase if needed (512MB minimum)

### Can't access service
- Verify port is open (5000 for local, 80/443 for cloud)
- Check firewall rules
- Verify service is running: `docker-compose ps` or platform status

### Conversion fails
- Check health endpoint for missing dependencies
- Verify file format is supported
- Check file size (max 2GB)
- Review logs for specific errors

### Authentication issues
- Verify credentials in `.env` or platform secrets
- Check `AUTH_USERNAME` and `AUTH_PASSWORD` are set correctly
- Ensure `FLASK_SECRET_KEY` is set

## 📝 Notes

- **Memory**: 512MB RAM is sufficient for most conversions
- **Storage**: Ensure sufficient disk space for uploads/outputs
- **Timeouts**: Large audiobooks (1GB+) may take 15-30 minutes
- **Cost**: Fly.io auto-scales to zero when idle = very low cost
- **HTTPS**: Automatic on Fly.io, Railway, Render

## 🎯 Ready for Production?

Check that you've completed:
- [ ] All items in Pre-Deployment Checklist
- [ ] Local testing successful
- [ ] Cloud deployment successful
- [ ] Security checklist completed
- [ ] Post-deployment verification passed

---

**Remember**: This tool is for personal use only. Convert only content you own. ⚖️
