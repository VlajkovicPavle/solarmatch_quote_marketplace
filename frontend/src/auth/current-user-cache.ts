import { API_ROUTES } from '../api/api-routes'
import { queryClient } from '../api/query-client.service'

export const currentUserQueryKey = Object.freeze([API_ROUTES.me.path])

export async function clearCurrentUser() {
  await queryClient.cancelQueries({
    queryKey: currentUserQueryKey,
    exact: true,
  })
  queryClient.setQueryData(currentUserQueryKey, null)
}
