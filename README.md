# Video Metadata Reader

A cross-platform desktop application for reading video metadata, with special focus on color space and transfer function information. The application supports drag-and-drop functionality and provides a clean, modern GUI.

## Features

- **Drag & Drop Support**: Simply drag video files onto the application window
- **Color Space Detection**: Extracts color space, transfer function, and color primaries information
- **Comprehensive Metadata**: Shows detailed video and audio stream information
- **Cross-Platform**: Works on macOS, Windows, and Linux
- **Modern GUI**: Clean, intuitive interface with progress indicators
- **Multiple File Formats**: Supports MP4, AVI, MOV, MKV, WMV, FLV, WebM, and more

## Screenshots

The application displays:
- File information (format, duration, size, bitrate)
- Color information (color space, transfer function, primaries, range)
- Video stream details (codec, resolution, frame rate, pixel format)
- Audio stream details (codec, sample rate, channels)

## Installation

### Prerequisites

1. **Python 3.7 or higher**
2. **FFmpeg** - Required for video metadata extraction

### Installing FFmpeg

#### macOS
```bash
# Using Homebrew
brew install ffmpeg

# Using MacPorts
sudo port install ffmpeg
```

#### Windows
1. Download FFmpeg from [https://ffmpeg.org/download.html](https://ffmpeg.org/download.html)
2. Extract to a folder (e.g., `C:\ffmpeg`)
3. Add the `bin` folder to your system PATH

#### Linux (Ubuntu/Debian)
```bash
sudo apt update
sudo apt install ffmpeg
```

### Installing the Application

1. **Clone or download this repository**
2. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

   If you encounter issues with `tkinterdnd2`, you can install it separately:
   ```bash
   pip install tkinterdnd2
   ```

## Usage

### Running the Application

#### macOS
```bash
# Use the macOS-specific script (recommended)
./run_macos.sh

# Or run directly with system Python
/usr/bin/python3 video_metadata_reader.py
```

#### Windows
```bash
# Double-click run.bat or run from command line
run.bat

# Or run directly
python video_metadata_reader.py
```

#### Linux
```bash
# Use the shell script
./run.sh

# Or run directly
python3 video_metadata_reader.py
```

### How to Use

1. **Launch the application**
2. **Select a video file** using one of these methods:
   - Drag and drop a video file onto the application window
   - Click "Browse" to select a file from the file dialog
   - Drag a file onto the file path entry field
3. **Click "Analyze Metadata"** to extract and display the video information
4. **View the results** in the organized tree view

### Understanding the Results

The application displays metadata in several categories:

#### File Information
- **Filename**: Name of the video file
- **Format Name**: Container format (MP4, AVI, etc.)
- **Duration**: Video length in HH:MM:SS format
- **Size**: File size in human-readable format
- **Bit Rate**: Overall bitrate of the file

#### Color Information
- **Color Space**: The color space used (e.g., bt709, bt2020nc)
- **Color Transfer**: Transfer function (e.g., bt709, smpte2084)
- **Color Primaries**: Color primaries (e.g., bt709, bt2020)
- **Color Range**: Color range (e.g., tv, pc)

#### Video Streams
- **Codec**: Video codec (e.g., h264, hevc)
- **Resolution**: Width x Height
- **Frame Rate**: Frames per second
- **Pixel Format**: Pixel format (e.g., yuv420p, yuv422p)
- **Profile**: Codec profile
- **Level**: Codec level

#### Audio Streams
- **Codec**: Audio codec (e.g., aac, mp3)
- **Sample Rate**: Audio sample rate
- **Channels**: Number of audio channels
- **Language**: Audio language (if available)

## Color Space Information

The application specifically extracts and displays color space metadata, which is crucial for:

- **Color Grading**: Understanding how colors were captured and should be processed
- **Broadcast Standards**: Ensuring compliance with broadcast color standards
- **Post-Production**: Making informed decisions about color transformations
- **Display Calibration**: Understanding the intended color space for proper display

### Common Color Spaces

- **BT.709**: Standard for HD content
- **BT.2020**: Standard for UHD/HDR content
- **DCI-P3**: Digital Cinema standard
- **sRGB**: Standard for web and general computing

### Transfer Functions

- **BT.709**: Standard gamma curve for HD
- **SMPTE 2084 (PQ)**: Perceptual Quantizer for HDR
- **HLG**: Hybrid Log-Gamma for HDR
- **Linear**: Linear light representation

## Troubleshooting

### Common Issues

1. **"ffprobe not found" error**
   - Ensure FFmpeg is installed and in your system PATH
   - Restart the application after installing FFmpeg

2. **"No module named '_tkinter'" error (macOS)**
   - Homebrew Python installations often lack tkinter support
   - Use the system Python: `/usr/bin/python3 video_metadata_reader.py`
   - Or install Python with tkinter: `brew install python-tk`
   - Use the provided `run_macos.sh` script for automatic detection

3. **Drag and drop not working**
   - Install `tkinterdnd2`: `pip install tkinterdnd2`
   - The application will still work without drag-and-drop using the Browse button

4. **No color information displayed**
   - Not all video files contain color space metadata
   - The information depends on how the video was encoded
   - Professional cameras and editing software typically include this metadata

5. **Application crashes or freezes**
   - Large video files may take longer to analyze
   - Ensure you have sufficient system memory
   - Try with smaller video files first

### Getting Help

If you encounter issues:

1. Check that FFmpeg is properly installed: `ffprobe -version`
2. Verify Python dependencies are installed: `pip list`
3. Try with a known video file that contains color metadata
4. Check the console output for error messages

## Technical Details

### Dependencies

- **tkinter**: GUI framework (included with Python)
- **tkinterdnd2**: Drag and drop functionality
- **ffmpeg-python**: Python bindings for FFmpeg
- **subprocess**: For running ffprobe commands
- **json**: For parsing metadata
- **threading**: For non-blocking UI during analysis

### Architecture

The application uses:
- **Multi-threaded analysis**: UI remains responsive during metadata extraction
- **FFprobe integration**: Leverages FFmpeg's powerful metadata extraction capabilities
- **Event-driven GUI**: Modern tkinter-based interface with drag-and-drop support
- **Cross-platform compatibility**: Works on all major operating systems

### Supported Video Formats

- MP4 (H.264, H.265/HEVC)
- AVI
- MOV (QuickTime)
- MKV (Matroska)
- WMV (Windows Media)
- FLV (Flash Video)
- WebM
- M4V
- 3GP
- And any other format supported by FFmpeg

## Contributing

Contributions are welcome! Areas for improvement:

- Additional metadata extraction
- Export functionality (JSON, CSV)
- Batch processing capabilities
- Enhanced color space visualization
- Plugin system for custom metadata extractors

## License

This project is open source and available under the MIT License.

## Acknowledgments

- FFmpeg project for the powerful video analysis tools
- Tkinter community for the GUI framework
- Contributors to the tkinterdnd2 library for drag-and-drop functionality
