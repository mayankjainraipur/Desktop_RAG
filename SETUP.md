# LocalRAG Desktop - Setup Guide

## Project Structure

The project has been initialized with Tauri v2, React, and TypeScript following the design specifications.

```
Desktop_RAG/
├── .kiro/                    # Kiro spec files
│   └── specs/
│       └── localrag-desktop/
│           ├── requirements.md
│           ├── design.md
│           └── tasks.md
├── src/                      # React frontend source
│   ├── assets/              # Static assets
│   ├── App.tsx              # Main React component
│   ├── App.css              # App styles
│   ├── main.tsx             # React entry point
│   └── vite-env.d.ts        # Vite type definitions
├── src-tauri/               # Tauri/Rust backend
│   ├── src/
│   │   ├── main.rs          # Rust entry point
│   │   └── lib.rs           # Tauri commands and setup
│   ├── icons/               # Application icons
│   ├── capabilities/        # Tauri capabilities config
│   ├── Cargo.toml           # Rust dependencies
│   ├── tauri.conf.json      # Tauri configuration
│   └── build.rs             # Build script
├── public/                  # Public static files
├── .vscode/                 # VS Code settings
├── package.json             # Node.js dependencies
├── tsconfig.json            # TypeScript config
├── vite.config.ts           # Vite bundler config
├── Readme.md                # Original project readme
└── SETUP.md                 # This file

```

## Technology Stack

### Desktop Shell
- **Tauri v2**: Native desktop application framework
- **Rust**: Backend language for Tauri

### Frontend
- **React 19.1.0**: UI framework
- **TypeScript 5.8.3**: Type-safe JavaScript
- **Vite 7.0.4**: Fast build tool and dev server

### Build Tools
- **@vitejs/plugin-react**: React support for Vite
- **@tauri-apps/cli**: Tauri command-line interface

## Prerequisites

Before you can run the application, you need to install:

1. **Node.js** (v22.14.0 or later) - ✅ Already installed
2. **npm** (v10.9.2 or later) - ✅ Already installed
3. **Rust** - ⚠️ Required for Tauri
   - Install from: https://www.rust-lang.org/learn/get-started
   - Run: `curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh` (Linux/macOS)
   - Or download installer from: https://www.rust-lang.org/tools/install (Windows)

4. **System Dependencies** (platform-specific)
   - **Windows**: Microsoft Visual Studio C++ Build Tools
   - **macOS**: Xcode Command Line Tools
   - **Linux**: See https://tauri.app/start/prerequisites/

## Installation

Dependencies have been installed:
```bash
npm install
```

## Development

### Running the Development Server

To start the development server with hot reload:

```bash
npm run tauri dev
```

This will:
1. Start the Vite dev server on http://localhost:1420
2. Launch the Tauri desktop application
3. Enable hot module replacement for React components

### Building for Production

To create a production build:

```bash
npm run tauri build
```

This will create platform-specific installers in `src-tauri/target/release/bundle/`

## Configuration

### Tauri Configuration

The main Tauri configuration is in `src-tauri/tauri.conf.json`:

- **Product Name**: LocalRAG Desktop
- **Identifier**: com.localrag.desktop
- **Window Size**: 1400x900 (min: 1024x768)
- **Bundle Targets**: All platforms (Windows, macOS, Linux)

### Vite Configuration

Vite is configured in `vite.config.ts`:

- **Dev Server Port**: 1420
- **HMR Port**: 1421
- **Strict Port**: Enabled (fails if port unavailable)

## Project Status

✅ **Completed:**
- Tauri v2 project initialized
- React + TypeScript frontend configured
- Vite build system set up
- Basic project structure established
- Dependencies installed
- Cross-platform build configuration ready

⚠️ **Pending:**
- Rust installation (required to run/build)
- Python FastAPI backend setup (Task 1.2)
- Backend integration with Tauri
- UI component implementation

## Next Steps

According to the implementation plan (tasks.md):

1. **Task 1.1** ✅ - Initialize Tauri v2 project (COMPLETED)
2. **Task 1.2** - Set up Python FastAPI backend project structure
3. **Task 1.3** - Configure Vite build system (COMPLETED)
4. **Task 1.4** - Set up development environment with hot reload (COMPLETED)
5. **Task 1.5** - Configure cross-platform build scripts (COMPLETED)

## Tauri Commands

The project includes a sample Tauri command in `src-tauri/src/lib.rs`:

```rust
#[tauri::command]
fn greet(name: &str) -> String {
    format!("Hello, {}! You've been greeted from Rust!", name)
}
```

This can be called from the frontend using:

```typescript
import { invoke } from "@tauri-apps/api/core";

const result = await invoke("greet", { name: "World" });
```

## Resources

- [Tauri Documentation](https://tauri.app/)
- [React Documentation](https://react.dev/)
- [Vite Documentation](https://vite.dev/)
- [TypeScript Documentation](https://www.typescriptlang.org/)

## Troubleshooting

### Rust Not Found

If you see "Rust not found" errors:
1. Install Rust from https://www.rust-lang.org/tools/install
2. Restart your terminal
3. Verify installation: `rustc --version`

### Port Already in Use

If port 1420 is already in use:
1. Stop the process using that port
2. Or modify the port in `vite.config.ts`

### Build Errors

If you encounter build errors:
1. Ensure all prerequisites are installed
2. Clear node_modules and reinstall: `rm -rf node_modules && npm install`
3. Clear Rust build cache: `cd src-tauri && cargo clean`

## License

See project documentation for license information.
