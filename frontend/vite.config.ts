import vue from '@vitejs/plugin-vue'
import { loadEnv } from 'vite'
import { defineConfig } from 'vitest/config'
import type { AppConfig } from './src/config/app-config'

const apiPathPattern = /^(\/[a-zA-Z0-9_-]+)+$/

export default defineConfig(({ command, mode }) => {
  const {
    VITE_API_PREFIX: apiPrefix,
    BACKEND_URL: backendUrl,
    BACKEND_API_PATH: backendApiPath,
  } = loadEnv(mode, import.meta.dirname, ['VITE_', 'BACKEND_'])
  if (!apiPrefix || !apiPathPattern.test(apiPrefix)) {
    throw new Error(
      'Set VITE_API_PREFIX in frontend/.env to a path such as /api.',
    )
  }
  if (command === 'serve') {
    if (!backendUrl) {
      throw new Error('Set BACKEND_URL in frontend/.env to the Django origin.')
    }
    if (!backendApiPath || !apiPathPattern.test(backendApiPath)) {
      throw new Error(
        'Set BACKEND_API_PATH in frontend/.env to the Django API path.',
      )
    }
  }
  const appConfig: AppConfig = { apiPrefix }

  return {
    plugins: [vue()],
    define: { __APP_CONFIG__: JSON.stringify(appConfig) },
    test: {
      environment: 'happy-dom',
    },
    server: {
      host: '127.0.0.1',
      port: 5173,
      strictPort: true,
      proxy: {
        [`^${apiPrefix}(?:/|\\?|$)`]: {
          target: backendUrl,
          changeOrigin: false,
          rewrite: (path) => backendApiPath + path.slice(apiPrefix.length),
        },
      },
    },
  }
})
