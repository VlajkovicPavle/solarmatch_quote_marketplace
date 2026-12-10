import type {
  LocationQuery,
  LocationQueryValue,
  RouteLocationNormalized,
} from 'vue-router'
import { Role } from '../auth/model/role.model'
import {
  DEFAULT_PAGE_SIZE,
  FIRST_PAGE,
} from '../collections/pagination-defaults'
import { projectListQueryParams } from '../projects/projects-routes'
import type { PageRoute } from '../router/model/page-route.model'
import { RouteName } from '../router/model/route-name.model'
import type { QuoteListRequestDto } from './dto/quote-list-request.dto'
import { QuoteSort } from './model/quote-sort.model'
import { QuoteStatus } from './model/quote-status.model'

type QueryValue = LocationQueryValue | LocationQueryValue[] | undefined

export function positiveInteger(value: QueryValue) {
  if (typeof value !== 'string' || !/^\d+$/.test(value)) return undefined
  const number = Number(value)
  return Number.isSafeInteger(number) && number > 0 ? number : undefined
}

export function quoteSource(query: LocationQuery, projectId?: number) {
  const projectPage = positiveInteger(query.page) ?? FIRST_PAGE
  const stateCode = typeof query.state === 'string' ? query.state : undefined
  const projectList = projectListQueryParams(projectPage, stateCode)
  const request: QuoteListRequestDto = {
    page: projectPage,
    size: DEFAULT_PAGE_SIZE,
  }
  if (projectId === undefined) {
    request.project_id = positiveInteger(query.project_id)
    request.status = Object.values(QuoteStatus).find(
      (value) => value === query.status,
    )
  } else {
    request.page = positiveInteger(query.quotePage) ?? FIRST_PAGE
    request.project_id = projectId
    request.sort = Object.values(QuoteSort).find(
      (value) => value === query.sort,
    )
  }
  return { projectId, projectList, request }
}

export type QuoteSource = ReturnType<typeof quoteSource>

export function quoteReadRequest(
  source: QuoteSource,
  role?: Role,
): QuoteListRequestDto {
  if (role === Role.Homeowner && source.projectId !== undefined) {
    return {
      ...source.request,
      sort: source.request.sort ?? QuoteSort.TotalPrice,
    }
  }
  const { page, size, status, project_id } = source.request
  if (role === Role.Installer && source.projectId !== undefined) {
    return { page, size, project_id, exclude_status: QuoteStatus.Withdrawn }
  }
  return { page, size, project_id, status }
}

export function quoteListRoute(source: QuoteSource, request = source.request) {
  if (source.projectId !== undefined) {
    return {
      name: RouteName.ProjectDetails,
      params: { projectId: source.projectId },
      query: {
        ...source.projectList,
        ...(request.page !== FIRST_PAGE && { quotePage: request.page }),
        ...(request.sort && { sort: request.sort }),
      },
    }
  }
  return {
    name: RouteName.Quotes,
    query: {
      ...(request.page !== FIRST_PAGE && { page: request.page }),
      ...(request.project_id && { project_id: request.project_id }),
      ...(request.status && { status: request.status }),
    },
  }
}

function detailProps(route: RouteLocationNormalized) {
  const projectId = route.params.projectId
  return {
    quoteId: route.params.quoteId,
    source: quoteSource(
      route.query,
      projectId === undefined ? undefined : Number(projectId),
    ),
  }
}

const quoteDetailPage = () =>
  import('../components/pages/quotes/QuoteDetails.page.vue')

export const quotesRoutes = [
  {
    path: 'quotes',
    name: RouteName.Quotes,
    component: () => import('../components/pages/quotes/Quotes.page.vue'),
    props: (route) => ({ source: quoteSource(route.query) }),
  },
  {
    path: 'quotes/:quoteId(\\d+)/details',
    name: RouteName.QuoteDetails,
    component: quoteDetailPage,
    props: detailProps,
  },
  {
    path: 'projects/:projectId(\\d+)/quotes/:quoteId(\\d+)/details',
    name: RouteName.ProjectQuoteDetails,
    component: quoteDetailPage,
    props: detailProps,
  },
] satisfies PageRoute[]
