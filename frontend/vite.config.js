<<<<<<< HEAD
import { defineConfig, loadEnv } from 'vite'
import react from '@vitejs/plugin-react'

function parseOrigin(url) {
  try {
    return new URL(url).origin
  } catch {
    return null
  }
}

function parseDevPort(corsOrigins) {
  for (const entry of String(corsOrigins || '').split(',')) {
    try {
      const parsed = new URL(entry.trim())
      if ((parsed.hostname === 'localhost' || parsed.hostname === '127.0.0.1') && parsed.port) {
        return Number(parsed.port)
      }
    } catch {
      continue
    }
  }
  return 5173
}

export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, '..', '')
  const apiOrigin = parseOrigin(env.VITE_API_BASE_URL)

  return {
    plugins: [react()],
    envDir: '..',
    server: {
      port: parseDevPort(env.CORS_ALLOWED_ORIGINS),
      ...(apiOrigin ? { proxy: { '/api': { target: apiOrigin, changeOrigin: true } } } : {}),
    },
  }
=======
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  envDir: '..',
  server: {
    port: 5173,
    proxy: {
      
      '/api': { target: 'http://127.0.0.1:8000', changeOrigin: true },
    },
  },
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
})
