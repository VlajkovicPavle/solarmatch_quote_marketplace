import { queryOptions, skipToken } from '@tanstack/vue-query'
import { API_ROUTES } from '../api/api-routes'
import { Role } from '../auth/model/role.model'
import type { ProjectListRequestDto } from './dto/project-list-request.dto'
import { listProjects } from './projects.service'

const projectFreshnessMs = 60_000

export function homeownerProjectsQuery(
  accountId: number | undefined,
  { page, size }: ProjectListRequestDto,
) {
  return queryOptions({
    queryKey: [API_ROUTES.projects.path, Role.Homeowner, accountId, page, size],
    staleTime: projectFreshnessMs,
    queryFn:
      accountId === undefined
        ? skipToken
        : ({ signal }) => listProjects({ page, size }, signal),
  })
}
