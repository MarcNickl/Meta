#!/usr/bin/env python3
"""
Installation script for Video Metadata Reader
Checks dependencies and guides users through setup
"""

import sys
import subprocess
import os
import platform

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 7):
        print("❌ Python 3.7 or higher is required")
        print(f"Current version: {sys.version}")
        return False
    print(f"✅ Python {sys.version.split()[0]} - Compatible")
    return True

def check_ffmpeg():
    """Check if FFmpeg is installed"""
    try:
        result = subprocess.run(['ffprobe', '-version'], 
                              capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            version_line = result.stdout.split('\n')[0]
            print(f"✅ FFmpeg found: {version_line}")
            return True
    except (subprocess.TimeoutExpired, FileNotFoundError):
        pass
    
    print("❌ FFmpeg not found")
    return False

def install_python_dependencies():
    """Install Python dependencies"""
    print("\n📦 Installing Python dependencies...")
    
    try:
        # Try to install requirements
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'], 
                      check=True)
        print("✅ Python dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install Python dependencies: {e}")
        return False

def install_tkinterdnd2():
    """Install tkinterdnd2 separately if needed"""
    try:
        import tkinterdnd2
        print("✅ tkinterdnd2 already installed")
        return True
    except ImportError:
        print("📦 Installing tkinterdnd2...")
        try:
            subprocess.run([sys.executable, '-m', 'pip', 'install', 'tkinterdnd2'], 
                          check=True)
            print("✅ tkinterdnd2 installed successfully")
            return True
        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to install tkinterdnd2: {e}")
            return False

def get_ffmpeg_installation_guide():
    """Get FFmpeg installation instructions for the current platform"""
    system = platform.system().lower()
    
    if system == "darwin":  # macOS
        return """
📋 FFmpeg Installation for macOS:

Option 1 - Using Homebrew (Recommended):
    brew install ffmpeg

Option 2 - Using MacPorts:
    sudo port install ffmpeg

Option 3 - Manual installation:
    1. Download from https://ffmpeg.org/download.html
    2. Extract and add to PATH
"""
    elif system == "windows":
        return """
📋 FFmpeg Installation for Windows:

1. Download FFmpeg from https://ffmpeg.org/download.html
2. Extract to a folder (e.g., C:\\ffmpeg)
3. Add the bin folder to your system PATH:
   - Open System Properties > Advanced > Environment Variables
   - Edit the PATH variable and add C:\\ffmpeg\\bin
   - Restart your terminal/command prompt
"""
    else:  # Linux
        return """
📋 FFmpeg Installation for Linux:

Ubuntu/Debian:
    sudo apt update
    sudo apt install ffmpeg

CentOS/RHEL/Fedora:
    sudo yum install ffmpeg
    # or
    sudo dnf install ffmpeg

Arch Linux:
    sudo pacman -S ffmpeg
"""

def main():
    """Main installation process"""
    print("🎬 Video Metadata Reader - Installation")
    print("=" * 50)
    
    # Check Python version
    if not check_python_version():
        print("\n❌ Please upgrade Python to version 3.7 or higher")
        return False
    
    # Check FFmpeg
    ffmpeg_installed = check_ffmpeg()
    
    # Install Python dependencies
    if not install_python_dependencies():
        print("\n❌ Failed to install Python dependencies")
        return False
    
    # Install tkinterdnd2
    if not install_tkinterdnd2():
        print("\n⚠️  tkinterdnd2 installation failed. Drag and drop will be disabled.")
    
    # Handle FFmpeg installation
    if not ffmpeg_installed:
        print("\n" + get_ffmpeg_installation_guide())
        print("\n⚠️  Please install FFmpeg and run this script again.")
        return False
    
    print("\n🎉 Installation completed successfully!")
    print("\n🚀 To run the application:")
    print("   python video_metadata_reader.py")
    
    return True

if __name__ == "__main__":
    success = main()
    if not success:
        sys.exit(1)
