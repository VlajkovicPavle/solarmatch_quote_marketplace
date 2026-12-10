export const PROJECTS_API_ROUTES = {
  projects: { path: 'v1/projects' },
  createProject: { path: 'homeowner/v1/projects' },
  editProject: { path: (id: number) => `homeowner/v1/projects/${id}/edit` },
  deleteProject: { path: (id: number) => `homeowner/v1/projects/${id}/delete` },
  roofTypes: { path: 'projects/v1/roof-types' },
}
