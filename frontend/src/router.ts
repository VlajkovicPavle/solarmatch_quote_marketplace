import { createRouter, createWebHistory } from 'vue-router'
import LandingPage from './pages/Landing.page.vue'

export const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [{ path: '/', name: 'home', component: LandingPage }],
})
