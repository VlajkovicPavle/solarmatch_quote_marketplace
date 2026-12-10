import { RouteName } from '../../../router/model/route-name.model'

export const installerNavigation = [
  { route: RouteName.Home, labelKey: 'navigation.home', icon: 'home' },
  { route: RouteName.Projects, labelKey: 'projects.title', icon: 'solar' },
  {
    route: RouteName.Quotes,
    labelKey: 'quotes.myQuotes',
    icon: 'documentBlank',
  },
] as const
