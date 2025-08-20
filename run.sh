#!/bin/bash
echo "Starting Video Metadata Reader..."

# Try system Python first (has tkinter)
if /usr/bin/python3 -c "import tkinter" 2>/dev/null; then
    echo "Using system Python (with tkinter support)"
    /usr/bin/python3 video_metadata_reader.py
else
    echo "Using default Python"
    python3 video_metadata_reader.py
fi
