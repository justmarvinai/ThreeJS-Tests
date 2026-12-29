import react from '@vitejs/plugin-react';
import { defineConfig } from 'vite';

export default defineConfig({
  plugins: [react()],
  build: {
    target: 'es2023',
    chunkSizeWarningLimit: 1600,
    // models and thumbnails must stay files: hashed, cached forever, loaded on demand
    assetsInlineLimit: 0,
  },
  server: { host: true },
});
