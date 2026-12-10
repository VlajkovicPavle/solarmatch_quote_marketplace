import type { PageRoute } from '../router/model/page-route.model'
import { RouteName } from '../router/model/route-name.model'

export const authRoutes = [
  {
    path: '/sign-in',
    name: RouteName.SignIn,
    component: () => import('../components/pages/auth/SignIn.page.vue'),
  },
] satisfies PageRoute[]
