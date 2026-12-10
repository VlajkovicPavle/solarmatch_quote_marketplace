import type { BeforeRequestHook, KyInstance } from 'ky'
import { API_ROUTES } from '../api-routes'

const CSRF_COOKIE_PREFIX = 'csrftoken='
const CSRF_HEADER = 'X-CSRFToken'
const SAFE_METHODS = new Set(['GET', 'HEAD', 'OPTIONS', 'TRACE'])

function readCsrfToken() {
  return document.cookie
    .split(';')
    .map((cookie) => cookie.trim())
    .find((cookie) => cookie.startsWith(CSRF_COOKIE_PREFIX))
    ?.slice(CSRF_COOKIE_PREFIX.length)
}

export function createCsrfInterceptor(
  transport: KyInstance,
): BeforeRequestHook {
  let csrfRequest: Promise<Response> | undefined

  async function getCsrfToken() {
    const current = readCsrfToken()
    if (current) return current

    csrfRequest ??= transport.get(API_ROUTES.csrf.path).finally(() => {
      csrfRequest = undefined
    })
    await csrfRequest

    const token = readCsrfToken()
    if (!token) throw new Error('The API did not supply a CSRF cookie.')
    return token
  }

  return async ({ request }) => {
    if (SAFE_METHODS.has(request.method)) return
    request.headers.set(CSRF_HEADER, await getCsrfToken())
  }
}
