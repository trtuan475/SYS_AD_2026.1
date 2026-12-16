import react from '@vitejs/plugin-react';
import { defineConfig } from 'vite';

// In Docker the backend is reachable as http://backend:4000; locally as localhost.
const apiTarget = process.env.VITE_API_PROXY ?? 'http://localhost:4000';

export default defineConfig({
  plugins: [react()],
  server: {
    host: true,
    port: 5173,
    proxy: {
      '/api': { target: apiTarget, changeOrigin: true },
      // Ảnh upload (avatar, ảnh sản phẩm) do backend phục vụ tại /uploads/...
      '/uploads': { target: apiTarget, changeOrigin: true },
    },
  },
});
