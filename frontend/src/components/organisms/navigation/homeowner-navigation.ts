import { RouteName } from '../../../router/model/route-name.model'

export const homeownerNavigation = [
  { route: RouteName.Home, labelKey: 'navigation.home', icon: 'home' },
  { route: RouteName.Projects, labelKey: 'projects.title', icon: 'solar' },
] as const
