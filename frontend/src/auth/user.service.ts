import { queryOptions } from '@tanstack/vue-query'
import { client } from '../api/api-client.service'
import { API_ROUTES } from '../api/api-routes'
import { HTTP_STATUS } from '../api/http-status'
import { queryClient } from '../api/query-client.service'
import { clearCurrentUser, currentUserQueryKey } from './current-user-cache'
import type { RegisterRequestDto } from './dto/register-request.dto'
import { userSummarySchema } from './dto/user-summary-response.dto'

// For /me and logout, a signed-out session is an expected response.
const allowSignedOut = {
  throwHttpErrors: (status: number) => status !== HTTP_STATUS.unauthorized,
}

export const currentUserQuery = queryOptions({
  queryKey: currentUserQueryKey,
  staleTime: Infinity,
  gcTime: Infinity,
  networkMode: 'always',
  queryFn: async ({ signal }) => {
    const request = client.get(API_ROUTES.me.path, {
      ...allowSignedOut,
      signal,
    })
    const response = await request
    if (response.status === HTTP_STATUS.unauthorized) return null
    return request.json(userSummarySchema)
  },
})

export async function register(account: RegisterRequestDto) {
  await client.post(API_ROUTES.register.path, { json: account })
}

export async function login(email: string, password: string) {
  await client.post(API_ROUTES.login.path, { json: { email, password } })
  await queryClient.resetQueries({
    queryKey: currentUserQuery.queryKey,
    exact: true,
  })
}

export async function logout() {
  await client.post(API_ROUTES.logout.path, allowSignedOut)
  await clearCurrentUser()
}
