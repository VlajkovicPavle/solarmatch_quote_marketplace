import { client } from '../api/api-client.service'
import { API_ROUTES } from '../api/api-routes'
import type { ProjectListRequestDto } from './dto/project-list-request.dto'
import { homeownerProjectListResponseSchema } from './dto/project-list-response.dto'

export function listProjects(
  { page, size }: ProjectListRequestDto,
  signal: AbortSignal,
) {
  return client
    .get(API_ROUTES.projects.path, { searchParams: { page, size }, signal })
    .json(homeownerProjectListResponseSchema)
}
