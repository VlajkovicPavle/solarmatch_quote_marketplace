import type { NavigationGuard } from 'vue-router'
import { queryClient } from '../api/query-client.service'
import { currentUserQuery } from '../auth/user.service'
import { RouteName } from './model/route-name.model'

export const requireSession: NavigationGuard = async (to) => {
  if (to.name === RouteName.SignIn) return

  try {
    const user = await queryClient.query(currentUserQuery)
    if (user === null) return { name: RouteName.SignIn }
  } catch {
    // The shell shows Retry without mounting the protected page.
  }
}
