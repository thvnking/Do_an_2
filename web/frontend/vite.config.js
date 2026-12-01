import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import { loadEnv } from 'vite';

export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), 'VITE_');
  // The API container publishes its internal port 10000 on host port 3001
  // in docker-compose.yml. Vite runs on the host, so it must use that host port.
  const apiTarget = env.VITE_API_PROXY_TARGET || 'http://localhost:3001';
  return {
    plugins: [react()],
    server: { proxy: { '/api': apiTarget, '/healthz': apiTarget } }
  };
});
