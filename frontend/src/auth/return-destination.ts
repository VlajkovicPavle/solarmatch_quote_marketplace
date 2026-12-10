import type { LocationQueryValue, Router } from 'vue-router'
import { RouteName } from '../pages/model/route-name.model'

type ReturnPath = LocationQueryValue | LocationQueryValue[] | undefined

export function returnDestination(router: Router, value: ReturnPath) {
  const home = { name: RouteName.Home }
  if (typeof value !== 'string' || !value.startsWith('/')) return home
  if (value.startsWith('//') || value.includes('\\') || /\s/.test(value))
    return home
  const route = router.resolve(value)
  if (
    !route.name ||
    route.name === RouteName.Login ||
    route.name === RouteName.SessionRetry
  )
    return home
  return route.fullPath
}
