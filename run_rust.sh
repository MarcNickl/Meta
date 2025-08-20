#!/bin/bash

echo "🚀 RUST MULTICORE Video Metadata Reader"
echo "⚡ The FASTEST metadata extraction possible!"
echo ""

# Check if binary exists
if [ ! -f "./target/release/video-metadata-reader" ]; then
    echo "Building RUST application..."
    ./build.sh
fi

echo "🚀 Launching RUST MULTICORE GUI application..."
echo "💥 Expect 10-100x faster performance than Python!"
echo ""

# Launch the GUI application
./target/release/video-metadata-reader
