import type { RouteLocationNormalized } from 'vue-router'
import { FIRST_PAGE } from '../collections/pagination-defaults'
import type { PageRoute } from '../router/model/page-route.model'
import { RouteName } from '../router/model/route-name.model'

function projectPageProps(route: RouteLocationNormalized) {
  const raw = route.query.page
  const page =
    typeof raw === 'string' && /^\d+$/.test(raw) ? Number(raw) : FIRST_PAGE
  return {
    page: Number.isSafeInteger(page) && page >= FIRST_PAGE ? page : FIRST_PAGE,
    stateCode:
      typeof route.query.state === 'string' ? route.query.state : undefined,
  }
}

export function projectListQueryParams(page: number, state?: string) {
  return {
    ...(page !== FIRST_PAGE && { page }),
    ...(state && { state }),
  }
}

export const projectsRoutes = [
  {
    path: 'projects',
    name: RouteName.Projects,
    props: projectPageProps,
    component: () => import('../components/pages/projects/Projects.page.vue'),
  },
  {
    path: 'projects/:projectId(\\d+)/details',
    name: RouteName.ProjectDetails,
    props: (route) => ({
      ...projectPageProps(route),
      projectId: route.params.projectId,
    }),
    component: () =>
      import('../components/pages/projects/ProjectDetails.page.vue'),
  },
] satisfies PageRoute[]
