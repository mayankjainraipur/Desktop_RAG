import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import path from "path";

// @ts-expect-error process is a nodejs global
const host = process.env.TAURI_DEV_HOST;

// https://vite.dev/config/
export default defineConfig(async () => ({
  plugins: [
    react({
      // Enable Fast Refresh for better development experience
      fastRefresh: true,
    }),
  ],

  // Path aliases for cleaner imports
  resolve: {
    alias: {
      "@": path.resolve(__dirname, "./src"),
      "@components": path.resolve(__dirname, "./src/components"),
      "@services": path.resolve(__dirname, "./src/services"),
      "@hooks": path.resolve(__dirname, "./src/hooks"),
      "@utils": path.resolve(__dirname, "./src/utils"),
      "@types": path.resolve(__dirname, "./src/types"),
      "@assets": path.resolve(__dirname, "./src/assets"),
    },
  },

  // Vite options tailored for Tauri development and only applied in `tauri dev` or `tauri build`
  //
  // 1. prevent Vite from obscuring rust errors
  clearScreen: false,

  // 2. tauri expects a fixed port, fail if that port is not available
  server: {
    port: 1420,
    strictPort: true,
    host: host || false,
    hmr: host
      ? {
          protocol: "ws",
          host,
          port: 1421,
        }
      : undefined,
    watch: {
      // 3. tell Vite to ignore watching `src-tauri`
      ignored: ["**/src-tauri/**", "**/backend/**"],
    },
  },

  // Environment variable prefix
  envPrefix: ["VITE_", "TAURI_"],

  // Build configuration
  build: {
    // Output directory (relative to project root)
    outDir: "dist",
    // Generate sourcemaps for production debugging
    sourcemap: false,
    // Minify using esbuild for faster builds
    minify: "esbuild",
    // Target modern browsers for better performance
    target: "esnext",
    // Chunk size warning limit
    chunkSizeWarningLimit: 1000,
    // Rollup options
    rollupOptions: {
      output: {
        // Manual chunk splitting for better caching
        manualChunks: {
          // Vendor chunks
          "react-vendor": ["react", "react-dom"],
          "tauri-vendor": ["@tauri-apps/api", "@tauri-apps/plugin-opener"],
        },
      },
    },
    // Asset inline limit (smaller assets will be inlined as base64)
    assetsInlineLimit: 4096,
  },

  // Optimize dependencies
  optimizeDeps: {
    include: ["react", "react-dom", "@tauri-apps/api"],
    exclude: ["@tauri-apps/cli"],
  },

  // Preview server configuration (for testing production builds)
  preview: {
    port: 1420,
    strictPort: true,
  },
}));
