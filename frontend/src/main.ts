import { VueQueryPlugin } from '@tanstack/vue-query'
import { createApp } from 'vue'
import App from './App.vue'
import { queryClient } from './api/query-client.service'
import { i18n } from './i18n'
import { router } from './router/router'
import { requireSession } from './router/session.guard'
import { initializeTheme } from './theme/theme.service'
import './styles/design-system-tokens.css'
import './styles/design-system-defaults.css'

initializeTheme()
const app = createApp(App)
app.use(VueQueryPlugin, { queryClient })
app.use(i18n)
router.beforeEach(requireSession)
app.use(router)
app.mount('#app')
