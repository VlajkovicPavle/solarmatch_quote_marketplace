export const API_ROUTES = Object.freeze({
  csrf: { path: 'public/v1/csrf', public: true },
  login: { path: 'public/v1/login', public: true },
  logout: { path: 'logout/v1' },
  register: { path: 'public/v1/register', public: true },
  me: { path: 'me/v1' },
  projects: { path: 'v1/projects' },
  states: { path: 'locations/v1/states' },
})
