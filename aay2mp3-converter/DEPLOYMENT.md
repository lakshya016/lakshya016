# Deployment Guide

This guide covers deploying the AAY to MP3 Converter to various cloud platforms optimized for low-powered instances.

## Table of Contents

- [Prerequisites](#prerequisites)
- [Local Testing](#local-testing)
- [Cloud Deployment Options](#cloud-deployment-options)
  - [Fly.io (Recommended)](#flyio-recommended)
  - [Railway](#railway)
  - [DigitalOcean](#digitalocean)
  - [AWS Lightsail](#aws-lightsail)
  - [Render](#render)
  - [VPS (Generic)](#vps-generic)

## Prerequisites

- Docker installed locally for testing
- Cloud platform account
- `.env` file configured with secure credentials

## Local Testing

Before deploying, test the application locally:

### Using Docker Compose (Recommended)

```bash
# Setup environment
cp .env.example .env
nano .env  # Edit with your credentials

# Run
./run-docker.sh

# Or manually
docker-compose up --build
```

### Using Local Python

```bash
./run-local.sh

# Or manually
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app.py
```

### Test the Service

```bash
./test-convert.sh
```

Or manually test at `http://localhost:5000`

## Cloud Deployment Options

### Fly.io (Recommended)

**Cost**: Free tier available, ~$2-5/month for low-powered instance

**Advantages**:
- Very low pricing
- Auto-scaling to zero
- Easy deployment
- Built-in SSL

**Steps**:

1. **Install flyctl**
```bash
curl -L https://fly.io/install.sh | sh
```

2. **Login**
```bash
fly auth login
```

3. **Create app**
```bash
fly launch --name aay2mp3-converter --region iad
# Answer prompts, don't deploy yet
```

4. **Set secrets**
```bash
fly secrets set AUTH_USERNAME=your-secure-username
fly secrets set AUTH_PASSWORD=your-secure-password
fly secrets set FLASK_SECRET_KEY=$(openssl rand -hex 32)
```

5. **Deploy**
```bash
fly deploy
```

6. **Access**
```bash
fly open
```

**Monitoring**:
```bash
fly logs
fly status
fly ssh console
```

### Railway

**Cost**: $5/month credit free, pay-as-you-go after

**Advantages**:
- Simple GitHub integration
- Automatic deployments
- Good free tier

**Steps**:

1. **Push to GitHub**
```bash
git init
git add .
git commit -m "Initial commit"
git remote add origin <your-repo>
git push -u origin main
```

2. **Deploy on Railway**
- Go to [railway.app](https://railway.app)
- Create new project
- Select "Deploy from GitHub repo"
- Choose your repository
- Add environment variables in Railway dashboard:
  - `AUTH_USERNAME`
  - `AUTH_PASSWORD`
  - `FLASK_SECRET_KEY`

3. **Generate Domain**
- Go to Settings → Generate Domain
- Access your app

### DigitalOcean

**Cost**: $4-6/month for small droplet

**Advantages**:
- Full control
- Predictable pricing
- Good documentation

**Steps**:

1. **Create Droplet**
- Choose Ubuntu 22.04
- Select $4/month plan (512MB RAM)
- Add SSH key

2. **Connect and Setup**
```bash
ssh root@your-droplet-ip

# Update system
apt-get update && apt-get upgrade -y

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sh get-docker.sh

# Install Docker Compose
apt-get install -y docker-compose

# Clone repository
git clone <your-repo> /opt/aay2mp3-converter
cd /opt/aay2mp3-converter
```

3. **Configure**
```bash
cp .env.example .env
nano .env  # Set your credentials
```

4. **Run**
```bash
docker-compose up -d
```

5. **Setup Reverse Proxy (Optional but Recommended)**

Install Caddy for automatic HTTPS:
```bash
apt install -y debian-keyring debian-archive-keyring apt-transport-https
curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/gpg.key' | gpg --dearmor -o /usr/share/keyrings/caddy-stable-archive-keyring.gpg
curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/debian.deb.txt' | tee /etc/apt/sources.list.d/caddy-stable.list
apt update
apt install caddy

# Configure Caddy
nano /etc/caddy/Caddyfile
```

Add:
```
your-domain.com {
    reverse_proxy localhost:5000
}
```

```bash
systemctl restart caddy
```

### AWS Lightsail

**Cost**: $3.50/month for smallest instance

**Steps**:

1. Create Lightsail instance (Ubuntu 22.04)
2. SSH into instance
3. Follow DigitalOcean steps above for Docker setup
4. Configure firewall to allow port 5000 (or 80/443 with reverse proxy)

### Render

**Cost**: Free tier available (sleeps after inactivity)

**Steps**:

1. Push to GitHub
2. Go to [render.com](https://render.com)
3. New → Web Service
4. Connect repository
5. Configure:
   - Build Command: `docker build -t aay2mp3 .`
   - Start Command: `docker run -p 5000:5000 aay2mp3`
   - Add environment variables
6. Deploy

### VPS (Generic)

For any VPS provider (Linode, Vultr, Hetzner, etc.):

1. **Provision VPS** with Ubuntu 22.04, minimum 512MB RAM
2. **Install Docker**
```bash
curl -fsSL https://get.docker.com -o get-docker.sh
sh get-docker.sh
```

3. **Deploy Application**
```bash
git clone <your-repo>
cd <repo-name>
cp .env.example .env
nano .env  # Configure
docker-compose up -d
```

4. **Configure Firewall**
```bash
ufw allow 22    # SSH
ufw allow 80    # HTTP
ufw allow 443   # HTTPS
ufw enable
```

## Post-Deployment

### 1. Test the Service

```bash
curl https://your-domain.com/health
```

### 2. Monitor

Check logs regularly:
```bash
# Docker
docker-compose logs -f

# Fly.io
fly logs

# Railway
View in dashboard
```

### 3. Backup

Setup periodic cleanup or backup of converted files:
```bash
# Add to crontab
0 0 * * * curl -X POST -u username:password https://your-domain.com/cleanup
```

### 4. Security Checklist

- ✅ Changed default credentials
- ✅ Strong password (16+ characters)
- ✅ HTTPS enabled
- ✅ Firewall configured
- ✅ Regular updates
- ✅ Monitoring enabled

## Cost Comparison

| Provider | Plan | RAM | CPU | Storage | Price/Month |
|----------|------|-----|-----|---------|-------------|
| Fly.io | Shared | 256MB | Shared | 3GB | ~$2-5* |
| Railway | Starter | 512MB | Shared | 1GB | $5 credit** |
| DigitalOcean | Droplet | 512MB | 1 | 10GB | $4 |
| AWS Lightsail | Micro | 512MB | 1 | 20GB | $3.50 |
| Render | Free | 512MB | Shared | - | Free*** |
| Vultr | Cloud | 512MB | 1 | 10GB | $2.50 |
| Hetzner | CX11 | 2GB | 1 | 20GB | €4.51 |

\* Scales to zero when not in use
\*\* $5 free credit monthly
\*\*\* Sleeps after 15min inactivity on free tier

## Troubleshooting

### Service Won't Start

Check dependencies:
```bash
docker-compose exec aay2mp3 aylet --version
docker-compose exec aay2mp3 ffmpeg -version
```

### Out of Memory

Increase Docker memory limit in `docker-compose.yml`:
```yaml
deploy:
  resources:
    limits:
      memory: 512M
```

### Slow Conversions

- Check server load: `htop`
- Increase timeout in app.py
- Consider upgrading instance

### Can't Access Service

1. Check if running: `docker-compose ps`
2. Check firewall: `ufw status`
3. Check logs: `docker-compose logs`

## Updating

### Pull Updates
```bash
cd /path/to/app
git pull
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

### Update Dependencies
```bash
docker-compose build --no-cache
docker-compose up -d
```

## Support

For issues:
1. Check health endpoint
2. Review logs
3. Test dependencies
4. Verify environment variables
5. Check firewall/network settings

---

**Recommended Setup for Personal Use**: Fly.io with auto-scaling to zero = ~$2-3/month with HTTPS included
