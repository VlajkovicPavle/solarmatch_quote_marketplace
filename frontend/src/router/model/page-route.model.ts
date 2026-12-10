import type { RouteRecordSingleView } from 'vue-router'
import type { RouteName } from './route-name.model'

export type PageRoute = RouteRecordSingleView & {
  name: RouteName
  component: NonNullable<RouteRecordSingleView['component']>
}
