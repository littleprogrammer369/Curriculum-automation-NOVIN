import { defineConfig } from "vitest/config";
import react from "@vitejs/plugin-react";
import path from "node:path";
import { buildApiProxy } from "./vite.proxy";

// --- Proxy (hotfix) ---
// The SPA mounts at base /barnamehsaz/ and sends API calls like
//   /barnamehsaz/api/v1/health
// buildApiProxy() matches that prefix, and Vite's `rewrite` option strips the
// SPA mount prefix so the request reaches the BARE backend origin as
//   /api/v1/health
// Set VITE_API_TARGET to the bare origin (e.g. http://backend:8000); do NOT
// append /api/v1 to the target, or the prefix would be doubled.
const apiTarget = process.env.VITE_API_TARGET ?? "http://127.0.0.1:8000";
const apiProxy = buildApiProxy(apiTarget);

export default defineConfig({
  base: "/barnamehsaz/",
  plugins: [react()],
  resolve: {
    alias: {
      "@": path.resolve(__dirname, "src"),
    },
  },
  server: {
    port: 5173,
    proxy: apiProxy,
  },
  preview: {
    port: 4173,
    proxy: apiProxy,
  },
  build: {
    outDir: "dist",
    sourcemap: true,
    rollupOptions: {
      output: {
        manualChunks: {
          react: ["react", "react-dom", "react-router-dom"],
        },
      },
    },
  },
  test: {
    environment: "jsdom",
    globals: true,
    setupFiles: ["./tests/setup.ts"],
    include: ["tests/**/*.test.{ts,tsx}"],
    css: false,
  },
});
