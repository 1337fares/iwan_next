import { createApp } from 'vue'
import App from './App.vue'
import router from './router'
import { initializeLocale } from './composables/useLocale'
import './style.css'

async function bootstrap() {
  await initializeLocale()

  createApp(App)
    .use(router)
    .mount('#app')
}

bootstrap()
