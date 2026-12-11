import { client } from '../api/api-client.service'
import { API_ROUTES } from '../api/api-routes'
import { Role } from '../auth/model/role.model'
import type { CreateProjectRequestDto } from './dto/create-project-request.dto'
import { projectDetailSchema } from './dto/project-detail.dto'
import type { ProjectListRequestDto } from './dto/project-list-request.dto'
import {
  homeownerProjectListResponseSchema,
  installerProjectListResponseSchema,
} from './dto/project-list-response.dto'

export async function createProject(
  draft: CreateProjectRequestDto,
  signal: AbortSignal,
) {
  await client.post(API_ROUTES.createProject.path, { json: draft, signal })
}

export async function editProject(
  id: number,
  revision: number,
  draft: CreateProjectRequestDto,
  signal: AbortSignal,
) {
  await client.put(API_ROUTES.editProject.path(id), {
    json: { ...draft, expected_revision: revision },
    signal,
  })
}

export async function deleteProject(
  id: number,
  revision: number,
  signal: AbortSignal,
) {
  await client.delete(API_ROUTES.deleteProject.path(id), {
    searchParams: { expected_revision: revision },
    signal,
  })
}

export function listProjects(
  role: Role,
  { page, size, state }: ProjectListRequestDto,
  signal: AbortSignal,
) {
  const installer = role === Role.Installer
  const searchParams = { page, size, ...(installer && state && { state }) }
  const schema = installer
    ? installerProjectListResponseSchema
    : homeownerProjectListResponseSchema
  return client
    .get(API_ROUTES.projects.path, { searchParams, signal })
    .json(schema)
}

export function getProject(id: number, signal: AbortSignal) {
  return client
    .get(API_ROUTES.projectDetail.path(id), { signal })
    .json(projectDetailSchema)
}
