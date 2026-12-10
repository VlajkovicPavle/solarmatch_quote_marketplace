import { queryOptions } from '@tanstack/vue-query'
import { client } from '../api/api-client.service'
import { API_ROUTES } from '../api/api-routes'
import { roofTypesResponseSchema } from './dto/roof-types-response.dto'

export const roofTypesQuery = queryOptions({
  queryKey: [API_ROUTES.roofTypes.path],
  staleTime: Infinity,
  queryFn: ({ signal }) =>
    client
      .get(API_ROUTES.roofTypes.path, { signal })
      .json(roofTypesResponseSchema),
})
