import { VueQueryPlugin } from '@tanstack/vue-query'
import { createApp } from 'vue'
import App from './App.vue'
import { i18n } from './i18n'
import { router } from './router'
import { initializeTheme } from './theme/theme.service'
import './styles/design-system-tokens.css'
import './styles/design-system-defaults.css'

initializeTheme()
const app = createApp(App)
app.use(VueQueryPlugin, {
  queryClientConfig: { defaultOptions: { queries: { retry: false } } },
})
app.use(i18n)
app.use(router)
app.mount('#app')
