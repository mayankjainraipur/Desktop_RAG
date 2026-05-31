# Vite Configuration Guide

## Overview

This project uses Vite as the build system for the React/TypeScript frontend, integrated with Tauri v2 for desktop application functionality.

## Configuration Features

### 1. Path Aliases

The following path aliases are configured for cleaner imports:

```typescript
import Component from '@components/Component'
import { useHook } from '@hooks/useHook'
import { service } from '@services/service'
import { utility } from '@utils/utility'
import type { Type } from '@types/Type'
import image from '@assets/image.png'
```

Available aliases:
- `@/*` → `./src/*`
- `@components/*` → `./src/components/*`
- `@services/*` → `./src/services/*`
- `@hooks/*` → `./src/hooks/*`
- `@utils/*` → `./src/utils/*`
- `@types/*` → `./src/types/*`
- `@assets/*` → `./src/assets/*`

### 2. Development Server

- **Port**: 1420 (fixed, required by Tauri)
- **Strict Port**: Enabled (fails if port is unavailable)
- **HMR**: Hot Module Replacement enabled
- **Watch**: Ignores `src-tauri` and `backend` directories

### 3. Build Optimization

#### Code Splitting
- **React Vendor**: React and React-DOM bundled separately
- **Tauri Vendor**: Tauri APIs bundled separately
- **Chunk Size Warning**: 1000 KB limit

#### Minification
- Uses esbuild for fast minification
- Target: ESNext for modern browsers

#### Assets
- Inline limit: 4 KB (smaller assets inlined as base64)
- Larger assets copied to dist/assets

### 4. Environment Variables

Environment variables must be prefixed with `VITE_` or `TAURI_` to be exposed to the client.

Example `.env.local`:
```env
VITE_APP_NAME=LocalRAG Desktop
VITE_APP_VERSION=0.1.0
VITE_API_URL=http://localhost:8000
```

Access in code:
```typescript
const appName = import.meta.env.VITE_APP_NAME
```

### 5. TypeScript Configuration

#### Main Config (tsconfig.json)
- Target: ES2020
- Module: ESNext
- JSX: react-jsx
- Strict mode enabled
- Path aliases configured

#### Node Config (tsconfig.node.json)
- For Vite config file
- Includes Node.js types
- Module resolution: bundler

## Scripts

### Development
```bash
npm run dev
```
Starts Vite dev server on port 1420 with HMR.

### Build
```bash
npm run build
```
1. Runs TypeScript compiler (type checking)
2. Builds optimized production bundle to `dist/`

### Preview
```bash
npm run preview
```
Previews production build locally on port 1420.

### Tauri Development
```bash
npm run tauri dev
```
Starts both Vite dev server and Tauri application.

### Tauri Build
```bash
npm run tauri build
```
Builds production Vite bundle and creates Tauri installer.

## Integration with Tauri

### Development Mode
- Tauri runs `npm run dev` before starting
- Loads frontend from `http://localhost:1420`
- HMR works seamlessly

### Production Build
- Tauri runs `npm run build` before bundling
- Loads frontend from `dist/` directory
- All assets are bundled into the application

## Performance Optimizations

1. **Dependency Pre-bundling**: React and Tauri APIs are pre-optimized
2. **Code Splitting**: Vendor chunks separated for better caching
3. **Tree Shaking**: Unused code eliminated in production
4. **Asset Optimization**: Images and fonts optimized automatically
5. **Fast Refresh**: React Fast Refresh enabled for instant updates

## Troubleshooting

### Port Already in Use
If port 1420 is already in use, the build will fail. Stop the process using that port or change the port in both `vite.config.ts` and `tauri.conf.json`.

### Path Alias Not Working
Ensure both `vite.config.ts` and `tsconfig.json` have matching path configurations.

### Build Errors
1. Run `npm run build` to see detailed error messages
2. Check TypeScript errors with `tsc --noEmit`
3. Clear cache: `rm -rf node_modules/.vite`

### HMR Not Working
1. Check that port 1421 (HMR port) is not blocked
2. Verify `src-tauri` is in the watch ignore list
3. Restart the dev server

## Best Practices

1. **Use Path Aliases**: Prefer `@components/Button` over `../../components/Button`
2. **Environment Variables**: Never commit `.env.local` with secrets
3. **Code Splitting**: Keep vendor chunks separate for better caching
4. **Asset Optimization**: Use appropriate image formats (WebP, SVG)
5. **Type Safety**: Leverage TypeScript for environment variables

## Future Enhancements

- [ ] Add CSS preprocessor (Sass/Less) if needed
- [ ] Configure PWA plugin for offline support
- [ ] Add bundle analyzer for size optimization
- [ ] Set up Vitest for unit testing
- [ ] Configure Storybook for component development
