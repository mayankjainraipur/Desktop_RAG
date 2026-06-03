# Build Instructions for LocalRAG Desktop

This document provides instructions for building LocalRAG Desktop on Windows, macOS, and Linux.

## Prerequisites

All platforms require:
- **Node.js** (v18 or higher)
- **Rust** (latest stable version from https://rustup.rs/)
- **npm** (comes with Node.js)

### Platform-Specific Prerequisites

#### Windows
- **Visual Studio Build Tools** or Visual Studio with C++ development tools
- **WebView2** (usually pre-installed on Windows 10/11)

#### macOS
- **Xcode Command Line Tools**: `xcode-select --install`
- macOS 11.0 or higher

#### Linux (Ubuntu/Debian)
Install required system dependencies:
```bash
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
```

## Build Scripts

### Quick Build Commands

```bash
# Install dependencies
npm install

# Development mode (with hot reload)
npm run tauri:dev

# Production build for current platform
npm run tauri:build

# Platform-specific builds
npm run tauri:build:win     # Windows (MSI)
npm run tauri:build:mac     # macOS (DMG, universal binary)
npm run tauri:build:linux   # Linux (DEB + AppImage)

# Build for all platforms (requires cross-compilation setup)
npm run tauri:build:all
```

### Platform-Specific Build Scripts

#### Windows
```powershell
# Using PowerShell
.\scripts\build-windows.ps1
```

Output location: `src-tauri/target/release/bundle/msi/`

#### macOS
```bash
# Using Bash
./scripts/build-macos.sh
```

Output location: `src-tauri/target/release/bundle/dmg/`

#### Linux
```bash
# Using Bash
./scripts/build-linux.sh
```

Output locations:
- DEB: `src-tauri/target/release/bundle/deb/`
- AppImage: `src-tauri/target/release/bundle/appimage/`

## Build Targets

### Windows
- **Target**: `x86_64-pc-windows-msvc`
- **Output Format**: MSI installer
- **Bundle Configuration**: NSIS installer with custom icon

### macOS
- **Target**: `universal-apple-darwin` (supports both Intel and Apple Silicon)
- **Output Format**: DMG disk image
- **Minimum System Version**: macOS 11.0
- **Code Signing**: Configure `signingIdentity` in `tauri.conf.json` for distribution

### Linux
- **Target**: `x86_64-unknown-linux-gnu`
- **Output Formats**:
  - DEB package (for Debian/Ubuntu-based distributions)
  - AppImage (portable, works on most Linux distributions)

## Cross-Platform Build Notes

### Building for Multiple Platforms

To build for all platforms, you typically need to build on each platform separately:
- Build Windows binaries on Windows
- Build macOS binaries on macOS
- Build Linux binaries on Linux

However, cross-compilation is possible with additional setup:

#### Cross-Compiling to Windows from Linux/macOS
```bash
# Add Windows target
rustup target add x86_64-pc-windows-msvc
# Additional toolchain setup required
```

#### Cross-Compiling to Linux from macOS/Windows
```bash
# Add Linux target
rustup target add x86_64-unknown-linux-gnu
# Docker or cross-compilation toolchain required
```

## Customizing Build Configuration

### Bundle Settings

Edit `src-tauri/tauri.conf.json` to customize:

```json
{
  "bundle": {
    "windows": {
      "wix": {
        "language": "en-US"
      },
      "nsis": {
        "installerIcon": "icons/icon.ico"
      }
    },
    "macOS": {
      "minimumSystemVersion": "11.0",
      "signingIdentity": "Developer ID Application: Your Name"
    },
    "linux": {
      "deb": {
        "depends": []
      }
    }
  }
}
```

### Application Metadata

Update in `src-tauri/tauri.conf.json`:
- `productName`: Display name of the application
- `version`: Application version
- `identifier`: Unique application identifier (e.g., `com.company.app`)

### Application Icons

Icons are located in `src-tauri/icons/`:
- `icon.ico` - Windows icon
- `icon.icns` - macOS icon
- `*.png` - Various sizes for different platforms

Replace these with your custom icons while maintaining the same filenames and sizes.

## Troubleshooting

### Common Issues

#### Windows: "MSVC build tools not found"
- Install Visual Studio Build Tools or Visual Studio with C++ development

#### macOS: "xcode-select: error"
- Install Xcode Command Line Tools: `xcode-select --install`

#### Linux: "webkit2gtk not found"
- Install system dependencies (see prerequisites above)

#### Build Fails with "cargo not found"
- Ensure Rust is installed and in PATH: `rustup update`

#### Out of Memory During Build
- Increase available RAM or use swap space
- Try building with fewer parallel jobs: `CARGO_BUILD_JOBS=2 npm run tauri:build`

### Clean Build

If you encounter issues, try a clean build:

```bash
# Clean all build artifacts
npm run clean

# Reinstall dependencies
rm -rf node_modules
npm install

# Clean Cargo cache (if needed)
cd src-tauri
cargo clean
cd ..

# Build again
npm run tauri:build
```

## Continuous Integration

For automated builds in CI/CD:

### GitHub Actions Example

```yaml
name: Build

on:
  push:
    branches: [ main ]

jobs:
  build:
    strategy:
      matrix:
        platform: [windows-latest, macos-latest, ubuntu-20.04]
    
    runs-on: ${{ matrix.platform }}
    
    steps:
      - uses: actions/checkout@v3
      
      - name: Setup Node.js
        uses: actions/setup-node@v3
        with:
          node-version: '18'
      
      - name: Install Rust
        uses: actions-rs/toolchain@v1
        with:
          toolchain: stable
      
      - name: Install Linux dependencies
        if: matrix.platform == 'ubuntu-20.04'
        run: |
          sudo apt-get update
          sudo apt-get install -y libwebkit2gtk-4.1-dev \
            build-essential curl wget file libssl-dev \
            libayatana-appindicator3-dev librsvg2-dev
      
      - name: Install dependencies
        run: npm install
      
      - name: Build
        run: npm run tauri:build
      
      - name: Upload artifacts
        uses: actions/upload-artifact@v3
        with:
          name: ${{ matrix.platform }}-build
          path: src-tauri/target/release/bundle/
```

## Distribution

### Code Signing

#### Windows
- Obtain a code signing certificate
- Configure `certificateThumbprint` in `tauri.conf.json`

#### macOS
- Enroll in Apple Developer Program
- Create Developer ID Application certificate
- Configure `signingIdentity` in `tauri.conf.json`
- Notarize the application: `xcrun notarytool submit`

#### Linux
- No code signing required for most distributions
- Optional: Sign DEB packages with GPG

### Release Checklist

1. Update version in `package.json` and `src-tauri/tauri.conf.json`
2. Update CHANGELOG.md
3. Test the application on all platforms
4. Build release binaries
5. Sign binaries (Windows and macOS)
6. Create GitHub release with artifacts
7. Update documentation and website

## Additional Resources

- [Tauri Documentation](https://tauri.app/v2/guides/)
- [Rust Installation Guide](https://www.rust-lang.org/tools/install)
- [Node.js Downloads](https://nodejs.org/)
- [Cross-Compilation Guide](https://tauri.app/v2/guides/building/cross-platform/)

## Support

For build issues specific to LocalRAG Desktop:
- Open an issue on GitHub
- Check existing issues for solutions
- Review the troubleshooting section above
