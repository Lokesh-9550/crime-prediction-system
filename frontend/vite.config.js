import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// During local development Vite proxies /api to the Flask backend on :8002,
// so the frontend code always talks to a relative "/api" path -- exactly like
// it does in production behind nginx. No CORS headaches, one code path.
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      '/api': {
        target: 'http://localhost:8002',
        changeOrigin: true,
      },
    },
  },
  preview: {
    port: 4173,
  },
})
