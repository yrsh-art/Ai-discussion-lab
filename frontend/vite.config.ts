import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'

// https://vitejs.dev/config/
export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    host: '0.0.0.0',
    port: 5175,
    proxy: {
      '/api': 'http://localhost:8003',
      '/ws': {
        target: 'ws://localhost:8003',
        ws: true,
      },
    },
  },
})
