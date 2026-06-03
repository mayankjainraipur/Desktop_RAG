# Windows Build Script for LocalRAG Desktop
# This script builds the application for Windows (MSI installer)

Write-Host "Building LocalRAG Desktop for Windows..." -ForegroundColor Green

# Check if Node.js is installed
if (-not (Get-Command node -ErrorAction SilentlyContinue)) {
    Write-Host "Error: Node.js is not installed" -ForegroundColor Red
    exit 1
}

# Check if Rust is installed
if (-not (Get-Command cargo -ErrorAction SilentlyContinue)) {
    Write-Host "Error: Rust is not installed" -ForegroundColor Red
    Write-Host "Please install Rust from https://rustup.rs/" -ForegroundColor Yellow
    exit 1
}

# Install dependencies if needed
Write-Host "Installing dependencies..." -ForegroundColor Cyan
npm install

# Clean previous builds
Write-Host "Cleaning previous builds..." -ForegroundColor Cyan
npm run clean

# Build the application
Write-Host "Building application for Windows (x86_64-pc-windows-msvc)..." -ForegroundColor Cyan
npm run tauri:build:win

if ($LASTEXITCODE -eq 0) {
    Write-Host "Build completed successfully!" -ForegroundColor Green
    Write-Host "Output location: src-tauri/target/release/bundle/msi/" -ForegroundColor Cyan
} else {
    Write-Host "Build failed!" -ForegroundColor Red
    exit 1
}
