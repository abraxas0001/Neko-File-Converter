# 🤖 Telegram File Converter Bot

A powerful Telegram bot that converts files between various formats including video, audio, images, and PDFs.

## ✨ Features

### 📹 Video Conversion (Requires FFmpeg)
- Convert to MP4 (H.264 + AAC)
- Extract audio to MP3
- Compress videos
- Change resolution (480p/720p)
- Change codecs

### 🎵 Audio Conversion (Requires FFmpeg)
- Convert to MP3
- Convert to AAC
- Change bitrate

### 🖼️ Image Conversion
- Convert to PDF
- Convert between formats (PNG/JPG/WebP)
- Automatic transparency handling

### 📄 PDF Operations
- Extract images from PDF
- Convert images to PDF
- Password-protected PDF detection

## 🚀 Quick Start

### Prerequisites

1. **Python 3.11+**
2. **FFmpeg** (optional, for video/audio conversion)
   - Download from: https://ffmpeg.org/download.html
   - Add to system PATH

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd File-Converter
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Configure environment variables:
   - Copy `.env.example` to `.env` (or edit `.env` directly)
   - Add your Telegram bot token
   - Add your Telegram user ID as owner

4. Run the bot:
```bash
python main.py
```

## ⚙️ Configuration

Edit `.env` file:

```env
# Telegram Bot Configuration
BOT_TOKEN=your_bot_token_here
OWNER_USER_ID=your_telegram_user_id

# File Processing Configuration
MAX_FILE_SIZE_MB=2048
TEMP_DIR=./temp
LOG_LEVEL=INFO

# FFmpeg Configuration
FFMPEG_TIMEOUT=300
VIDEO_QUALITY=23
AUDIO_BITRATE=128k
```

## 📝 Usage

1. Start a chat with your bot on Telegram
2. Send `/start` to see the welcome message
3. Send any supported file
4. Choose a conversion option from the inline buttons
5. Wait for the conversion to complete
6. Download your converted file!

## 🔧 Admin Commands

- `/stats` - View bot statistics (owner only)
- `/cleanup` - Clean up temporary files (owner only)
- `/help` - Show help message

## 📊 Supported File Types

| Type | Input Formats | Output Formats |
|------|--------------|----------------|
| Video | MP4, AVI, MOV, MKV, WebM | MP4, MP3 (audio) |
| Audio | MP3, AAC, WAV, FLAC, OGG | MP3, AAC |
| Image | PNG, JPG, WebP, GIF, BMP | PNG, JPG, WebP, PDF |
| PDF | PDF | PNG images |

## 🏗️ Project Structure

```
File-Converter/
├── main.py                 # Bot entry point
├── handlers/               # Telegram message handlers
│   ├── file_handler.py
│   ├── conversion_handler.py
│   └── progress_handler.py
├── converters/             # File conversion modules
│   ├── video_converter.py
│   ├── audio_converter.py
│   ├── image_converter.py
│   └── pdf_converter.py
├── utils/                  # Utility modules
│   ├── config.py
│   ├── file_utils.py
│   ├── models.py
│   ├── progress_tracker.py
│   └── error_parser.py
├── tests/                  # Test suite
└── requirements.txt        # Python dependencies
```

## 🧪 Testing

Run tests:
```bash
pytest tests/
```

Run specific test:
```bash
pytest tests/test_image_converter.py -v
```

## 🐛 Troubleshooting

### FFmpeg Not Found
- Download FFmpeg from https://ffmpeg.org/download.html
- Extract and add to system PATH
- Restart the bot

### Bot Not Responding
- Check bot token is correct
- Ensure no other bot instance is running
- Check internet connection

### File Size Limit
- Default limit is 2GB
- Telegram API limit for bots is 50MB per file
- For larger files, consider using Telegram Bot API's file upload methods

## 📄 License

MIT License - See LICENSE file for details

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📧 Support

For issues and questions, please open an issue on GitHub.

## 🙏 Acknowledgments

- python-telegram-bot library
- FFmpeg project
- Pillow (PIL Fork)
- img2pdf and pdf2image libraries