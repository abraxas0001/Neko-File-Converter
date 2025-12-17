# 🚀 Deployment Guide

This guide covers different deployment options for the Telegram File Converter Bot.

## 🖥️ Local Development

### Prerequisites
- Python 3.11+
- FFmpeg (optional, for video/audio conversion)

### Setup
1. Clone repository
2. Install dependencies: `pip install -r requirements.txt`
3. Configure `.env` file
4. Run: `python main.py`

## ☁️ Cloud Deployment

### Heroku

1. **Create Heroku app:**
```bash
heroku create your-bot-name
```

2. **Add buildpacks:**
```bash
heroku buildpacks:add --index 1 https://github.com/jonathanong/heroku-buildpack-ffmpeg-latest.git
heroku buildpacks:add --index 2 heroku/python
```

3. **Set environment variables:**
```bash
heroku config:set BOT_TOKEN=your_bot_token
heroku config:set OWNER_USER_ID=your_user_id
heroku config:set MAX_FILE_SIZE_MB=50
```

4. **Create Procfile:**
```
worker: python main.py
```

5. **Deploy:**
```bash
git push heroku main
heroku ps:scale worker=1
```

### Railway

1. **Connect GitHub repository**
2. **Add environment variables in Railway dashboard**
3. **Railway will auto-deploy on push**

### DigitalOcean App Platform

1. **Create new app from GitHub**
2. **Configure environment variables**
3. **Set run command:** `python main.py`

## 🐳 Docker Deployment

### Dockerfile
```dockerfile
FROM python:3.11-slim

# Install FFmpeg
RUN apt-get update && apt-get install -y ffmpeg && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python", "main.py"]
```

### Docker Compose
```yaml
version: '3.8'
services:
  bot:
    build: .
    environment:
      - BOT_TOKEN=${BOT_TOKEN}
      - OWNER_USER_ID=${OWNER_USER_ID}
      - MAX_FILE_SIZE_MB=2048
    volumes:
      - ./temp:/app/temp
    restart: unless-stopped
```

### Build and Run
```bash
docker build -t telegram-converter-bot .
docker run -d --env-file .env telegram-converter-bot
```

## 🔧 Production Configuration

### Environment Variables
```env
# Required
BOT_TOKEN=your_bot_token
OWNER_USER_ID=your_user_id

# Optional
MAX_FILE_SIZE_MB=2048
TEMP_DIR=./temp
LOG_LEVEL=INFO
FFMPEG_TIMEOUT=300
VIDEO_QUALITY=23
AUDIO_BITRATE=128k
```

### Logging
- Set `LOG_LEVEL=WARNING` for production
- Consider using external logging services
- Monitor disk space for temp files

### Security
- Keep bot token secure
- Regularly update dependencies
- Monitor resource usage
- Set up automatic cleanup

## 📊 Monitoring

### Health Checks
```python
# Add to main.py for health endpoint
from telegram.ext import CommandHandler

async def health_command(update, context):
    await update.message.reply_text("Bot is healthy! ✅")

app.add_handler(CommandHandler("health", health_command))
```

### Metrics
- Monitor memory usage
- Track conversion success/failure rates
- Monitor temp directory size
- Track user activity

## 🔄 Updates and Maintenance

### Automatic Updates
```bash
# Create update script
#!/bin/bash
git pull origin main
pip install -r requirements.txt
systemctl restart telegram-bot
```

### Backup
- Backup configuration files
- Monitor logs for errors
- Regular dependency updates

## 🚨 Troubleshooting

### Common Issues

1. **Bot not starting:**
   - Check bot token
   - Verify Python version
   - Check dependencies

2. **FFmpeg errors:**
   - Ensure FFmpeg is installed
   - Check PATH configuration
   - Verify file permissions

3. **Memory issues:**
   - Monitor temp directory
   - Implement cleanup cron job
   - Adjust file size limits

4. **Network issues:**
   - Check firewall settings
   - Verify internet connectivity
   - Monitor API rate limits

### Log Analysis
```bash
# View recent logs
tail -f bot.log

# Search for errors
grep -i error bot.log

# Monitor resource usage
htop
```

## 📈 Scaling

### Horizontal Scaling
- Use load balancer
- Multiple bot instances
- Shared storage for temp files

### Vertical Scaling
- Increase memory/CPU
- Optimize conversion settings
- Implement caching

### Performance Optimization
- Async processing
- Queue management
- Resource pooling
- Caching strategies

## 🔐 Security Best Practices

1. **Environment Variables:**
   - Never commit secrets to git
   - Use secure secret management
   - Rotate tokens regularly

2. **File Handling:**
   - Validate file types
   - Scan for malware
   - Limit file sizes
   - Clean up temp files

3. **Access Control:**
   - Implement user restrictions
   - Monitor usage patterns
   - Rate limiting
   - Admin-only commands

4. **Network Security:**
   - Use HTTPS
   - Firewall configuration
   - VPN for admin access
   - Regular security updates