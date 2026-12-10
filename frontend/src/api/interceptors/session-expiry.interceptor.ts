import type { AfterResponseHook } from 'ky'
import { clearCurrentUser } from '../../auth/current-user-cache'
import { appConfig } from '../../config/app-config'
import { RouteName } from '../../router/model/route-name.model'
import { router } from '../../router/router'
import { API_ROUTES } from '../api-routes'
import { HTTP_STATUS } from '../http-status'

const excludedPaths = new Set(
  Object.values(API_ROUTES)
    .filter(
      (route) =>
        ('public' in route && route.public) ||
        route === API_ROUTES.me ||
        route === API_ROUTES.logout,
    )
    .map((route) => `${appConfig.apiPrefix}/${route.path}`),
)

let loginRedirectPending = false

async function redirectToSignIn() {
  const current = router.currentRoute.value
  if (loginRedirectPending || current.name === RouteName.SignIn) return

  loginRedirectPending = true
  try {
    await router.replace({ name: RouteName.SignIn })
  } catch {
    // A navigation error must not change the API result.
  } finally {
    loginRedirectPending = false
  }
}

export const sessionExpiryInterceptor: AfterResponseHook = async ({
  request,
  response,
}) => {
  if (response.status !== HTTP_STATUS.unauthorized) return
  if (excludedPaths.has(new URL(request.url).pathname)) return

  await clearCurrentUser()
  void redirectToSignIn()
}
