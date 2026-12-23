import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import frappeui from 'frappe-ui/vite'

export default defineConfig({
  plugins: [
    frappeui({
      frontendRoute: '/iwan-next',
      frappeProxy: true,
      buildConfig: {
        outDir: '../iwan_next/public/frontend',
        baseUrl: '/assets/iwan_next/frontend/',
        indexHtmlPath: '../iwan_next/www/iwan_next.html',
        emptyOutDir: true,
      },
    }),
    vue(),
  ],
  server: {
    allowedHosts: ['backend'],
  },
})
