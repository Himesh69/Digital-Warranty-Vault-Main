import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  server: {
    host: true, // Allow external access
    allowedHosts: [
      '.ngrok.io',
      '.ngrok-free.dev',
      '.ngrok-free.app',
      'localhost'
    ],
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
        secure: false,
      }
    },
    watch: {
      ignored: ['**/node_modules/**', '**/C:/Windows/**', '**/mnt/c/Windows/**'],
      usePolling: true,
      interval: 1000
    }
  }
})
