import { queryOptions, skipToken } from '@tanstack/vue-query'
import { API_ROUTES } from '../api/api-routes'
import type { UserSummaryResponseDto } from '../auth/dto/user-summary-response.dto'
import { Role } from '../auth/model/role.model'
import type { ProjectListRequestDto } from './dto/project-list-request.dto'
import { listProjects } from './projects.service'

const projectFreshnessMs = 60_000

function projectsKey(role: Role | undefined, accountId: number | undefined) {
  return [API_ROUTES.projects.path, role, accountId]
}

export function homeownerProjectsKey(accountId: number | undefined) {
  return projectsKey(Role.Homeowner, accountId)
}

export function projectsQuery(
  account: UserSummaryResponseDto | null | undefined,
  request: ProjectListRequestDto,
) {
  return queryOptions({
    queryKey: [
      ...projectsKey(account?.type, account?.id),
      request.page,
      request.size,
      ...(account?.type === Role.Installer ? [request.state] : []),
    ],
    staleTime: projectFreshnessMs,
    queryFn: account
      ? ({ signal }) => listProjects(account.type, request, signal)
      : skipToken,
  })
}
