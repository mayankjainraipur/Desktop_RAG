#!/bin/bash
# Linux Build Script for LocalRAG Desktop
# This script builds the application for Linux (DEB and AppImage)

set -e

echo "Building LocalRAG Desktop for Linux..."

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo "Error: Node.js is not installed"
    exit 1
fi

# Check if Rust is installed
if ! command -v cargo &> /dev/null; then
    echo "Error: Rust is not installed"
    echo "Please install Rust from https://rustup.rs/"
    exit 1
fi

# Check if we're on Linux
if [[ "$OSTYPE" != "linux-gnu"* ]]; then
    echo "Warning: This script is intended to run on Linux"
fi

# Install system dependencies for Tauri (Ubuntu/Debian)
if command -v apt-get &> /dev/null; then
    echo "Checking system dependencies..."
    sudo apt-get update
    sudo apt-get install -y \
        libwebkit2gtk-4.1-dev \
        build-essential \
        curl \
        wget \
        file \
        libssl-dev \
        libayatana-appindicator3-dev \
        librsvg2-dev
fi

# Install dependencies if needed
echo "Installing dependencies..."
npm install

# Clean previous builds
echo "Cleaning previous builds..."
npm run clean

# Build the application
echo "Building application for Linux (x86_64-unknown-linux-gnu)..."
npm run tauri:build:linux

echo "Build completed successfully!"
echo "Output location: src-tauri/target/release/bundle/deb/ and src-tauri/target/release/bundle/appimage/"
