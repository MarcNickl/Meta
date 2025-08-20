# Quick Start Guide

## 🚀 Get Started in 3 Steps

### 1. Install FFmpeg

**macOS:**
```bash
brew install ffmpeg
```

**Windows:**
- Download from https://ffmpeg.org/download.html
- Extract and add to PATH

**Linux:**
```bash
sudo apt install ffmpeg  # Ubuntu/Debian
```

### 2. Run the Application

**macOS:**
```bash
./run_macos.sh
```

**Windows:**
```bash
run.bat
```

**Linux:**
```bash
./run.sh
```

### 3. Use the Application

1. **Drag and drop** a video file onto the window
2. **Click "Analyze Metadata"**
3. **View the results** including color space information

## 🎯 What You'll See

The application will show you:

- **File Information**: Format, duration, size, bitrate
- **Color Information**: Color space, transfer function, primaries, range
- **Video Streams**: Codec, resolution, frame rate, pixel format
- **Audio Streams**: Codec, sample rate, channels

## 🔍 Color Space Examples

**BT.709**: Standard HD content
**BT.2020**: UHD/HDR content  
**SMPTE 2084 (PQ)**: HDR transfer function
**HLG**: Hybrid Log-Gamma for HDR

## ❓ Need Help?

- Run `python test_installation.py` to check your setup
- Check the full README.md for detailed instructions
- Ensure FFmpeg is installed and in your PATH

## 🎬 Supported Formats

MP4, AVI, MOV, MKV, WMV, FLV, WebM, M4V, 3GP, and more!
