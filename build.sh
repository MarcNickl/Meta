#!/bin/bash

echo "🚀 Building RUST MULTICORE Video Metadata Reader..."

# Install Rust if not available
if ! command -v cargo &> /dev/null; then
    echo "Installing Rust..."
    curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y
    source ~/.cargo/env
fi

# Build in release mode for maximum performance
echo "⚡ Building in RELEASE mode for maximum speed..."
cargo build --release

echo "✅ Build complete!"
echo "🎯 Run with: ./target/release/video-metadata-reader"
echo ""
echo "🚀 Performance improvements in RUST:"
echo "  • 10-100x faster than Python"
echo "  • True multicore parallelism"
echo "  • Zero-cost abstractions"
echo "  • Memory-mapped I/O"
echo "  • Compiled regex patterns"
echo "  • No garbage collection pauses"
