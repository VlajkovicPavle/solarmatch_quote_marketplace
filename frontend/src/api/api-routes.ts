import { AUTH_API_ROUTES } from '../auth/auth-api-routes'
import { LOCATIONS_API_ROUTES } from '../locations/locations-api-routes'
import { PROJECTS_API_ROUTES } from '../projects/projects-api-routes'

export const API_ROUTES = Object.freeze({
  ...AUTH_API_ROUTES,
  ...PROJECTS_API_ROUTES,
  ...LOCATIONS_API_ROUTES,
})
