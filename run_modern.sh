#!/bin/bash
echo "🎬 Video Metadata Reader - Modern GUI"
echo "====================================="

# Check if PyQt6 is installed
if /usr/bin/python3 -c "import PyQt6" 2>/dev/null; then
    echo "✅ PyQt6 found - Using modern GUI"
    /usr/bin/python3 video_metadata_reader_modern.py
else
    echo "❌ PyQt6 not found"
    echo "💡 Installing PyQt6..."
    /usr/bin/python3 -m pip install PyQt6
    
    if /usr/bin/python3 -c "import PyQt6" 2>/dev/null; then
        echo "✅ PyQt6 installed successfully"
        /usr/bin/python3 video_metadata_reader_modern.py
    else
        echo "❌ Failed to install PyQt6"
        echo "💡 Try installing manually: /usr/bin/python3 -m pip install PyQt6"
        echo "💡 Or use the classic version: ./run_macos.sh"
        exit 1
    fi
fi
