import type { PageRoute } from '../router/model/page-route.model'
import { RouteName } from '../router/model/route-name.model'

export const homeRoutes = [
  {
    path: '',
    name: RouteName.Home,
    component: () => import('../components/pages/Home.page.vue'),
  },
] satisfies PageRoute[]
