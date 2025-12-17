# Quick Start Guide - Telegram File Converter Bot

## Prerequisites
- Python 3.8+
- FFmpeg (optional, for video/audio conversion)
- Telegram Bot Token
- Internet connection

## Installation

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure environment**:
   Create a `.env` file with:
   ```env
   BOT_TOKEN=your_bot_token_here
   OWNER_USER_ID=your_telegram_user_id
   MAX_FILE_SIZE_MB=2048
   TEMP_DIR=./temp
   LOG_LEVEL=INFO
   ```

3. **Verify installation**:
   ```bash
   python test_bot_startup.py
   ```
   
   Expected output: `✅ All tests passed!`

## Running the Bot

### Start the bot:
```bash
python main.py
```

### Stop the bot:
Press `Ctrl+C`

## Testing

### Run all tests:
```bash
python -m pytest tests/ -v
```

### Run specific test file:
```bash
python -m pytest tests/test_config.py -v
```

### Check test coverage:
```bash
python -m pytest tests/ --cov=. --cov-report=html
```

## Bot Commands

### User Commands
- `/start` - Welcome message and bot introduction
- `/help` - Usage instructions and supported formats
- `/health` - Check bot and converter status

### Admin Commands (Owner only)
- `/stats` - View system statistics
- `/cleanup` - Clean up temporary files

## Supported File Types

### Video (📹)
- **Formats**: MP4, AVI, MOV, MKV
- **Conversions**: 
  - Convert to MP4
  - Extract audio to MP3
  - Compress video
  - Change resolution (480p/720p)

### Audio (🎵)
- **Formats**: MP3, AAC, WAV, FLAC
- **Conversions**:
  - Convert to MP3/AAC
  - Change bitrate
  - Preserve metadata

### Images (🖼️)
- **Formats**: PNG, JPG, WebP, GIF
- **Conversions**:
  - Convert to PDF
  - Change format (PNG/JPG/WebP)
  - Handle transparency

### Documents (📄)
- **Formats**: PDF
- **Conversions**:
  - Extract images from PDF
  - Merge images to PDF

## Troubleshooting

### Bot won't start
1. Check `.env` file exists and has correct values
2. Verify bot token is valid
3. Check Python version: `python --version`
4. Reinstall dependencies: `pip install -r requirements.txt --force-reinstall`

### Timeout errors
The bot now has robust timeout handling with:
- 30-second timeouts (6x longer than default)
- Automatic 3-attempt retry
- User-friendly error messages

If timeouts persist:
1. Check internet connection
2. Verify Telegram API status: https://status.telegram.org/
3. Check logs: `tail -f bot.log`

### FFmpeg not found
Video and audio conversion require FFmpeg:

**Windows**:
1. Download from: https://ffmpeg.org/download.html
2. Extract to `C:\ffmpeg`
3. Add to PATH or place in bot directory

**Linux/Mac**:
```bash
# Ubuntu/Debian
sudo apt install ffmpeg

# macOS
brew install ffmpeg
```

Verify installation:
```bash
ffmpeg -version
```

### File conversion fails
1. Check file format is supported
2. Verify file size is under limit (2GB default)
3. Check logs for specific error
4. Try with a smaller test file

### Tests failing
1. Ensure all dependencies installed
2. Check Python version compatibility
3. Run: `python -m pytest tests/ -v --tb=short`
4. Check specific test output for details

## Monitoring

### View logs:
```bash
# Real-time log monitoring
tail -f bot.log

# Search for errors
grep -i error bot.log

# Search for timeouts
grep -i timeout bot.log
```

### Check bot health:
Send `/health` command to the bot

### System stats (Admin only):
Send `/stats` command to view:
- Memory usage
- Disk usage
- Temp directory size
- Configuration

## Performance Tips

1. **Regular cleanup**: Use `/cleanup` command to remove old temp files
2. **Monitor disk space**: Large file conversions use temporary storage
3. **Network stability**: Ensure stable internet connection
4. **Resource limits**: Adjust `MAX_FILE_SIZE_MB` based on server capacity

## Security Notes

- Bot token is sensitive - never commit to version control
- Owner ID restricts admin commands
- Temp files are automatically cleaned up
- User data is not logged (privacy-preserving)

## Getting Help

1. Check logs: `bot.log`
2. Review error messages in bot chat
3. Run diagnostics: `python test_bot_startup.py`
4. Check documentation:
   - `README.md` - Overview
   - `DEPLOYMENT.md` - Deployment guide
   - `TIMEOUT_FIXES.md` - Network issue fixes
   - `FFMPEG_INSTALL.md` - FFmpeg setup

## Development

### Project structure:
```
.
├── main.py                 # Bot entry point
├── handlers/              # Message and conversion handlers
├── converters/            # File conversion modules
├── utils/                 # Utilities and configuration
├── tests/                 # Test suite
└── .env                   # Configuration (create this)
```

### Running in development:
```bash
# Set log level to DEBUG
echo "LOG_LEVEL=DEBUG" >> .env

# Run bot
python main.py
```

### Adding new converters:
1. Create converter in `converters/`
2. Add tests in `tests/`
3. Update `handlers/conversion_handler.py`
4. Add conversion options in `utils/file_utils.py`

## Production Deployment

See `DEPLOYMENT.md` for detailed production deployment instructions including:
- Systemd service setup
- Process management
- Monitoring and logging
- Backup strategies
- Security hardening

## Quick Reference

| Task | Command |
|------|---------|
| Start bot | `python main.py` |
| Run tests | `python -m pytest tests/` |
| Check health | Send `/health` to bot |
| View logs | `tail -f bot.log` |
| Cleanup | Send `/cleanup` to bot |
| Stop bot | `Ctrl+C` |

## Status

✅ All systems operational
✅ 61/61 tests passing
✅ Timeout issues resolved
✅ Production ready

**Version**: 1.0.0
**Last Updated**: 2025-12-17
