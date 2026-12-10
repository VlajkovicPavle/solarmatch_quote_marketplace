# SolarMatch frontend

Start with [How to build a frontend feature](docs/how-to-build-a-feature.md) for development work.
Use the [user flows](docs/user-flows.md) for account, project, and quote behavior.
See [UI conventions](docs/ui-conventions.md) for pages, forms, and shared controls.
See [API and state](docs/api-and-state.md) for route access, requests, and cache rules.

## Run and check

For the full demo, use the [root Compose instructions](../README.md#run-locally). Compose supplies the frontend configuration. Vite forwards `/api` to `http://backend:8000`.

For a host development server, use Node.js 22.13+ LTS and npm. Run these commands from `frontend/`:

```sh
cp -n .env.example .env
npm ci
npm run dev
```

Open <http://127.0.0.1:5173/>. For API requests, start Django with the [host instructions](../README.md#run-the-development-servers-outside-docker).
Set `VITE_API_PREFIX` in `frontend/.env` to the public API path, such as `/api` or `/gateway/api`. Use a leading slash and omit the trailing slash. Vite supplies this build-time value through [`appConfig`](src/config/app-config.ts). Restart Vite or rebuild after a change.
In `frontend/.env`, set `BACKEND_URL` to the Django origin and `BACKEND_API_PATH` to its API base path. For local Django, use `http://127.0.0.1:8000` and `/api`, respectively.
Vite replaces `VITE_API_PREFIX` with `BACKEND_API_PATH` and forwards the request to `BACKEND_URL`. It preserves the browser host for Django's CSRF check. In production, configure the reverse proxy to use the same paths.

| Command                | Purpose                                                     |
| ---------------------- | ----------------------------------------------------------- |
| `npm run lint`         | Check Vue and TypeScript with ESLint.                       |
| `npm run format:check` | Check formatting with Prettier.                             |
| `npm run format`       | Apply Prettier.                                             |
| `npm run typecheck`    | Check TypeScript and Vue templates.                         |
| `npm run build`        | Check types and create `dist/`.                             |
| `npm run preview`      | Serve the production build locally.                         |
| `npm test`             | Run the frontend Vitest suites in [`test/`](test/).         |
