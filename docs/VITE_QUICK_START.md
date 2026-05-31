# Vite Quick Start Guide

## Quick Commands

```bash
# Development
npm run dev              # Start dev server (http://localhost:1420)
npm run tauri dev        # Start Tauri + Vite dev server

# Build
npm run build            # Build for production
npm run preview          # Preview production build
npm run tauri build      # Build Tauri application

# Type Checking
npx tsc --noEmit         # Check TypeScript errors
```

## Path Aliases Cheat Sheet

```typescript
// ✅ Use path aliases (recommended)
import Button from '@components/Button'
import { useAuth } from '@hooks/useAuth'
import { api } from '@services/api'
import { formatDate } from '@utils/formatDate'
import type { User } from '@types/User'
import logo from '@assets/logo.png'

// ❌ Avoid relative paths
import Button from '../../components/Button'
import { useAuth } from '../../../hooks/useAuth'
```

## Environment Variables

### Setup
1. Copy `.env.example` to `.env.local`
2. Add your variables (must start with `VITE_`)

```env
VITE_APP_NAME=LocalRAG Desktop
VITE_API_URL=http://localhost:8000
```

### Usage
```typescript
const appName = import.meta.env.VITE_APP_NAME
const apiUrl = import.meta.env.VITE_API_URL
```

## Common Issues

### Port 1420 Already in Use
```bash
# Windows
netstat -ano | findstr :1420
taskkill /PID <PID> /F

# Linux/Mac
lsof -ti:1420 | xargs kill -9
```

### HMR Not Working
1. Check port 1421 is not blocked
2. Restart dev server: `npm run dev`

### Build Errors
```bash
# Clear cache and rebuild
rm -rf node_modules/.vite
npm run build
```

### TypeScript Errors
```bash
# Check for type errors
npx tsc --noEmit

# Restart TypeScript server in VS Code
Ctrl+Shift+P → "TypeScript: Restart TS Server"
```

## Project Structure

```
src/
├── components/     # React components (@components/*)
├── services/       # API and business logic (@services/*)
├── hooks/          # Custom React hooks (@hooks/*)
├── utils/          # Utility functions (@utils/*)
├── types/          # TypeScript types (@types/*)
├── assets/         # Images, fonts, etc. (@assets/*)
├── App.tsx         # Main app component
└── main.tsx        # Entry point
```

## Build Output

```
dist/
├── index.html                    # Entry HTML
└── assets/
    ├── *.css                     # Bundled styles
    ├── react-vendor-*.js         # React libraries
    ├── tauri-vendor-*.js         # Tauri APIs
    └── index-*.js                # Application code
```

## Performance Tips

1. **Code Splitting**: Vendor chunks are automatically split
2. **Lazy Loading**: Use `React.lazy()` for route-based splitting
3. **Asset Optimization**: Images < 4KB are inlined as base64
4. **Tree Shaking**: Unused code is automatically removed

## Development Workflow

1. **Start Development**
   ```bash
   npm run dev
   ```

2. **Make Changes**
   - Edit files in `src/`
   - Changes auto-reload with HMR

3. **Test Build**
   ```bash
   npm run build
   npm run preview
   ```

4. **Test with Tauri**
   ```bash
   npm run tauri dev
   ```

## VS Code Integration

### Recommended Extensions
- ESLint
- Prettier
- TypeScript Vue Plugin (Volar)
- Tailwind CSS IntelliSense

### Settings
```json
{
  "typescript.tsdk": "node_modules/typescript/lib",
  "typescript.enablePromptUseWorkspaceTsdk": true
}
```

## Resources

- [Vite Documentation](https://vitejs.dev/)
- [Tauri Documentation](https://tauri.app/)
- [React Documentation](https://react.dev/)
- Full configuration details: See `VITE_CONFIG.md`
