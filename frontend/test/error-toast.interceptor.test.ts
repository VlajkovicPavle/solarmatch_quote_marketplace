import ky, { HTTPError } from 'ky'
import { afterEach, expect, it, vi } from 'vitest'
import { API_ROUTES } from '../src/api/api-routes'
import { HTTP_STATUS } from '../src/api/http-status'
import { errorToastInterceptor } from '../src/api/interceptors/error-toast.interceptor'
import { appConfig } from '../src/config/app-config'
import { ToastType } from '../src/notifications/model/toast-type.model'
import { showToast } from '../src/notifications/toast.service'

vi.mock('../src/notifications/toast.service', () => ({ showToast: vi.fn() }))

const client = ky.create({
  prefix: new URL(appConfig.apiPrefix, location.origin).href,
  hooks: { beforeError: [errorToastInterceptor] },
})

afterEach(() => vi.clearAllMocks())

it('shows the API error message once and rejects the failed request', async () => {
  // Arrange
  const message = 'Invalid credentials.'
  const response = Response.json(
    {
      error: { code: 'forbidden', message, reference_id: crypto.randomUUID() },
    },
    { status: HTTP_STATUS.unauthorized },
  )

  // Act and Assert
  await expect(
    client.post(API_ROUTES.login.path, { fetch: async () => response }),
  ).rejects.toBeInstanceOf(HTTPError)
  expect(showToast).toHaveBeenCalledExactlyOnceWith(ToastType.Error, message)
})

it('rejects a cancelled request without an error toast', async () => {
  // Arrange
  const cancellation = new DOMException('Request cancelled', 'AbortError')
  const fetch = vi.fn().mockRejectedValue(cancellation)

  // Act and Assert
  await expect(client.post(API_ROUTES.login.path, { fetch })).rejects.toBe(
    cancellation,
  )
  expect(showToast).not.toHaveBeenCalled()
})
