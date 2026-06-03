#!/bin/bash
# macOS Build Script for LocalRAG Desktop
# This script builds the application for macOS (DMG installer)

set -e

echo "Building LocalRAG Desktop for macOS..."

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

# Check if we're on macOS
if [[ "$OSTYPE" != "darwin"* ]]; then
    echo "Warning: This script is intended to run on macOS"
fi

# Install dependencies if needed
echo "Installing dependencies..."
npm install

# Clean previous builds
echo "Cleaning previous builds..."
npm run clean

# Build the application
echo "Building application for macOS (universal binary)..."
npm run tauri:build:mac

echo "Build completed successfully!"
echo "Output location: src-tauri/target/release/bundle/dmg/"
