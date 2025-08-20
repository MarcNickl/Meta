#!/bin/bash
echo "🎬 Video Metadata Reader for macOS"
echo "=================================="

# Check if system Python has tkinter
if /usr/bin/python3 -c "import tkinter" 2>/dev/null; then
    echo "✅ Using system Python (with tkinter support)"
    /usr/bin/python3 video_metadata_reader.py
else
    echo "❌ System Python doesn't have tkinter"
    echo "💡 Try installing Python with tkinter support:"
    echo "   brew install python-tk"
    echo ""
    echo "Or use the system Python if available"
    exit 1
fi
