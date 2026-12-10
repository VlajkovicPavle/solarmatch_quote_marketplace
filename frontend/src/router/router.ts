import {
  createRouter,
  createWebHistory,
  type RouteRecordSingleView,
} from 'vue-router'
import { RouteName } from './model/route-name.model'

type PageRoute = RouteRecordSingleView & {
  name: RouteName
  component: NonNullable<RouteRecordSingleView['component']>
}

export const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      component: () => import('../components/templates/AppShell.layout.vue'),
      children: [
        {
          path: '',
          name: RouteName.Home,
          component: () => import('../components/pages/Home.page.vue'),
        } satisfies PageRoute,
        {
          path: 'projects',
          name: RouteName.Projects,
          component: () =>
            import('../components/pages/projects/Projects.page.vue'),
        } satisfies PageRoute,
      ],
    },
    {
      path: '/sign-in',
      name: RouteName.SignIn,
      component: () => import('../components/pages/auth/SignIn.page.vue'),
    } satisfies PageRoute,
    {
      path: '/:pathMatch(.*)*',
      redirect: { name: RouteName.Home, params: {}, query: {}, hash: '' },
    },
  ],
})
