import { queryOptions } from '@tanstack/vue-query'
import { client } from '../api/api-client.service'
import { API_ROUTES } from '../api/api-routes'
import type { StateListRequestDto } from './dto/state-list-request.dto'
import { stateListResponseSchema } from './dto/state-list-response.dto'

export function statesQuery(params: StateListRequestDto) {
  return queryOptions({
    queryKey: [API_ROUTES.states.path, params],
    staleTime: Infinity,
    queryFn: ({ signal }) =>
      client
        .get(API_ROUTES.states.path, { searchParams: params, signal })
        .json(stateListResponseSchema),
  })
}
