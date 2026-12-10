import ky from 'ky'
import { expect, it, vi } from 'vitest'
import { API_ROUTES } from '../src/api/api-routes'
import { HTTP_STATUS } from '../src/api/http-status'
import { sessionExpiryInterceptor } from '../src/api/interceptors/session-expiry.interceptor'
import * as accountCache from '../src/auth/current-user-cache'
import { appConfig } from '../src/config/app-config'
import { RouteName } from '../src/router/model/route-name.model'
import { router } from '../src/router/router'

it('ends the session only for a protected 401, not a failed login', async () => {
  // Arrange
  const clear = vi.spyOn(accountCache, 'clearCurrentUser').mockResolvedValue()
  const redirect = vi.spyOn(router, 'replace').mockResolvedValue()
  const client = ky.create({
    prefix: new URL(appConfig.apiPrefix, location.origin).href,
    fetch: async () => new Response(null, { status: HTTP_STATUS.unauthorized }),
    hooks: { afterResponse: [sessionExpiryInterceptor] },
    throwHttpErrors: false,
  })

  try {
    // Act and Assert
    await client.post(API_ROUTES.login.path)
    expect(clear).not.toHaveBeenCalled()
    expect(redirect).not.toHaveBeenCalled()

    await client.get(API_ROUTES.projects.path)
    expect(clear).toHaveBeenCalledOnce()
    expect(redirect).toHaveBeenCalledExactlyOnceWith({ name: RouteName.SignIn })
  } finally {
    vi.restoreAllMocks()
  }
})
