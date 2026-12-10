import { createRouter, createWebHistory } from 'vue-router'
import { authRoutes } from '../auth/auth-routes'
import { homeRoutes } from '../home/home-routes'
import { projectsRoutes } from '../projects/projects-routes'
import { quotesRoutes } from '../quotes/quotes-routes'
import { RouteName } from './model/route-name.model'

export const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      component: () => import('../components/templates/AppShell.layout.vue'),
      children: [...homeRoutes, ...projectsRoutes, ...quotesRoutes],
    },
    ...authRoutes,
    {
      path: '/:pathMatch(.*)*',
      redirect: { name: RouteName.Home, params: {}, query: {}, hash: '' },
    },
  ],
})
