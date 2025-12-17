# 🎬 FFmpeg Installation Guide

FFmpeg is required for video and audio conversion features. This guide covers installation on different operating systems.

## 🪟 Windows

### Method 1: Download Pre-built Binaries (Recommended)

1. **Download FFmpeg:**
   - Go to https://ffmpeg.org/download.html
   - Click "Windows" and select "Windows builds by BtbN"
   - Download the latest release (ffmpeg-master-latest-win64-gpl.zip)

2. **Extract and Install:**
   ```cmd
   # Extract to C:\ffmpeg
   # The structure should be: C:\ffmpeg\bin\ffmpeg.exe
   ```

3. **Add to PATH:**
   - Open System Properties → Advanced → Environment Variables
   - Edit "Path" in System Variables
   - Add: `C:\ffmpeg\bin`
   - Click OK and restart Command Prompt

4. **Verify Installation:**
   ```cmd
   ffmpeg -version
   ```

### Method 2: Using Chocolatey
```cmd
# Install Chocolatey first: https://chocolatey.org/install
choco install ffmpeg
```

### Method 3: Using Winget
```cmd
winget install Gyan.FFmpeg
```

## 🐧 Linux

### Ubuntu/Debian
```bash
sudo apt update
sudo apt install ffmpeg
```

### CentOS/RHEL/Fedora
```bash
# CentOS/RHEL
sudo yum install epel-release
sudo yum install ffmpeg

# Fedora
sudo dnf install ffmpeg
```

### Arch Linux
```bash
sudo pacman -S ffmpeg
```

### From Source (Advanced)
```bash
# Install dependencies
sudo apt install build-essential yasm cmake libtool libc6 libc6-dev unzip wget libnuma1 libnuma-dev

# Download and compile
wget https://ffmpeg.org/releases/ffmpeg-snapshot.tar.bz2
tar xjvf ffmpeg-snapshot.tar.bz2
cd ffmpeg
./configure
make
sudo make install
```

## 🍎 macOS

### Using Homebrew (Recommended)
```bash
# Install Homebrew first: https://brew.sh
brew install ffmpeg
```

### Using MacPorts
```bash
sudo port install ffmpeg
```

### Manual Installation
1. Download from https://evermeet.cx/ffmpeg/
2. Extract and move to `/usr/local/bin/`
3. Make executable: `chmod +x /usr/local/bin/ffmpeg`

## 🐳 Docker

### Using Official FFmpeg Image
```dockerfile
FROM jrottenberg/ffmpeg:4.4-alpine
# Your bot code here
```

### Adding FFmpeg to Python Image
```dockerfile
FROM python:3.11-slim

# Install FFmpeg
RUN apt-get update && \
    apt-get install -y ffmpeg && \
    rm -rf /var/lib/apt/lists/*

# Your bot setup here
```

## ✅ Verification

After installation, verify FFmpeg is working:

```bash
# Check version
ffmpeg -version

# Check available codecs
ffmpeg -codecs

# Test conversion (creates test.mp4)
ffmpeg -f lavfi -i testsrc=duration=1:size=320x240:rate=1 test.mp4
```

## 🔧 Configuration for Bot

The bot automatically detects FFmpeg in these locations:

### Windows
- `C:\ffmpeg\bin\ffmpeg.exe`
- `C:\Program Files\ffmpeg\bin\ffmpeg.exe`
- `C:\Program Files (x86)\ffmpeg\bin\ffmpeg.exe`
- Current directory: `./ffmpeg.exe`
- System PATH

### Linux/macOS
- System PATH (`/usr/bin/ffmpeg`, `/usr/local/bin/ffmpeg`, etc.)

## 🚨 Troubleshooting

### "FFmpeg not found" Error

1. **Check Installation:**
   ```bash
   which ffmpeg  # Linux/macOS
   where ffmpeg  # Windows
   ```

2. **Check PATH:**
   ```bash
   echo $PATH  # Linux/macOS
   echo %PATH%  # Windows
   ```

3. **Manual Path Configuration:**
   If FFmpeg is installed but not in PATH, you can modify the bot code:
   ```python
   # In converters/video_converter.py
   self.ffmpeg_path = "/path/to/your/ffmpeg"
   ```

### Permission Errors
```bash
# Linux/macOS
sudo chmod +x /usr/local/bin/ffmpeg

# Windows: Run as Administrator
```

### Codec Issues
```bash
# Check available codecs
ffmpeg -codecs | grep h264
ffmpeg -codecs | grep aac
```

### Performance Issues
- Use hardware acceleration if available:
  ```bash
  ffmpeg -hwaccel auto -i input.mp4 output.mp4
  ```

## 📊 Features by Platform

| Feature | Windows | Linux | macOS | Docker |
|---------|---------|-------|-------|--------|
| H.264 Encoding | ✅ | ✅ | ✅ | ✅ |
| AAC Audio | ✅ | ✅ | ✅ | ✅ |
| Hardware Acceleration | ⚠️ | ✅ | ✅ | ⚠️ |
| GPU Encoding | ⚠️ | ✅ | ✅ | ❌ |

## 🎯 Recommended Settings

For the bot, these FFmpeg settings provide good quality/performance balance:

```bash
# Video conversion
ffmpeg -i input.mp4 -c:v libx264 -crf 23 -preset medium -c:a aac output.mp4

# Audio extraction
ffmpeg -i input.mp4 -vn -c:a mp3 -b:a 192k output.mp3

# Video compression
ffmpeg -i input.mp4 -c:v libx264 -crf 28 -preset slow -c:a aac -b:a 128k output.mp4
```

## 🔗 Additional Resources

- [FFmpeg Official Documentation](https://ffmpeg.org/documentation.html)
- [FFmpeg Wiki](https://trac.ffmpeg.org/)
- [Codec Guide](https://trac.ffmpeg.org/wiki/Encode)
- [Hardware Acceleration](https://trac.ffmpeg.org/wiki/HWAccelIntro)

## 💡 Tips

1. **For Development:** Use pre-built binaries for quick setup
2. **For Production:** Consider compiling with specific optimizations
3. **For Docker:** Use multi-stage builds to reduce image size
4. **For CI/CD:** Cache FFmpeg installation to speed up builds