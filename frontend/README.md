# SolarMatch frontend

The Vue 3 scaffold serves a public page at `/`. The header offers three theme options: System, Light, and Dark. The scaffold has no account or marketplace screens.

## Run and check

Use Node.js 22.13+ LTS and npm. Run these commands from `frontend/`:

```sh
cp -n .env.example .env
npm ci
npm run dev
```

Open <http://127.0.0.1:5173/>. For API requests, start Django with the [root instructions](../README.md#run-locally).
Set `VITE_API_PREFIX` in `frontend/.env` to the public API path, such as `/api` or `/gateway/api`. Use a leading slash and omit the trailing slash. Vite supplies this build-time value through [`appConfig`](src/config/app-config.ts). Restart Vite or rebuild after a change.
In `frontend/.env`, set `BACKEND_URL` to the Django origin and `BACKEND_API_PATH` to its API base path. For local Django, use `http://127.0.0.1:8000` and `/api`, respectively.
Vite replaces `VITE_API_PREFIX` with `BACKEND_API_PATH` and forwards the request to `BACKEND_URL`. It preserves the browser host for Django's CSRF check. In production, configure the reverse proxy to use the same paths.

| Command                | Purpose                                      |
| ---------------------- | -------------------------------------------- |
| `npm run lint`         | Check Vue and TypeScript with ESLint.        |
| `npm run format:check` | Check formatting with Prettier.              |
| `npm run format`       | Apply Prettier.                              |
| `npm run typecheck`    | Check TypeScript and Vue templates.          |
| `npm run build`        | Check types and create `dist/`.              |
| `npm run preview`      | Serve the production build locally.          |
| `npm test`             | Run Vitest. No suites exist in the scaffold. |

## Layout

- [`main.ts`](src/main.ts) installs the English catalog, router, and global styles. [`router.ts`](src/router.ts) owns browser route declarations.
- [`App.vue`](src/App.vue) displays the current page inside [`AppShell.layout.vue`](src/templates/AppShell.layout.vue).
- The [theme model](src/theme/model/theme.model.ts) defines the choices and default. The [theme service](src/theme/theme.service.ts) owns the theme state, saved choice, and root `data-theme` attribute. `main.ts` initializes it before mount, even if the layout has no theme selector.
- The app shell passes the current theme to [`ThemeSelect.molecule.vue`](src/components/molecules/ThemeSelect.molecule.vue) and sends changes to the theme service.
- [`components/`](src/components/) holds shared UI by atomic layer. Atoms provide controls; molecules combine controls; organisms present a section. Presentational components receive props and emit actions.
- [`templates/`](src/templates/) owns responsive layout. [`pages/`](src/pages/) holds public pages. Add role-specific pages and API contracts under the owning feature when needed.
- [`i18n/en.ts`](src/i18n/en.ts) owns English UI text, including accessible names.

## API requests

The [Ky client](src/api/api-client.service.ts) exposes `client.get`, `client.post`, and `client.put` directly. Define all backend endpoint paths that the frontend uses in [`API_ROUTES`](src/api/api-routes.ts), relative to `appConfig.apiPrefix`. For example, use `client.get(API_ROUTES.states, { searchParams, signal })`. The [state list request DTO](src/locations/dto/state-list-request.dto.ts) defines the query parameters. Pass request bodies as `json`. For an empty success response, await the request directly.

For a JSON response, define a Zod Mini schema in the feature's DTO file. Import Zod Mini from `zod/mini`. Derive the DTO type with `z.infer<typeof schema>`. Pass the schema to Ky with `.json(schema)`. Ky returns the validated data or throws `SchemaValidationError` if the JSON does not match. See the [state list DTO](src/locations/dto/state-list-response.dto.ts).

Ky runs the client's `beforeRequest` hooks in array order. The [CSRF interceptor](src/api/interceptors/csrf.interceptor.ts) is first. It reads the current token for each unsafe request, including after login. If the cookie is absent, concurrent unsafe requests share one request for the [CSRF cookie](../backend/users/README.md). That request uses the base transport, so it bypasses the client's hooks.

Ky preserves the HTTP status on `HTTPError`. Use [`getApiErrorDetail(error)`](src/api/api-error-detail.ts) for the backend `code`, `message`, and `reference_id`. If the body is absent or does not match the [error schema](src/api/dto/api-error-response.dto.ts), the helper returns `undefined`.

### Toast notifications

[`App.vue`](src/App.vue) hosts one Vue Sonner display for all routes. The [error interceptor](src/api/interceptors/error-toast.interceptor.ts) shows one toast for each failed Ky request, except cancellations. It uses the validated API message when available, or a localized fallback. The caller still receives the original error. Keep inline field errors and page error states. Do not repeat the request error toast in a component. Invalid JSON and schema mismatches after a successful response fall outside the Ky error hook.

Call [`showToast(type, message)`](src/notifications/toast.service.ts) directly from a component or service. Choose a [`ToastType`](src/notifications/model/toast-type.model.ts): `Error` for red, `Success` for green, or `Warning` for yellow. Each toast has a close button and uses Vue Sonner’s default four-second duration.

After a user action changes data or a preference, its owner calls `showToast(ToastType.Success, message)` with a localized message that names the result. For an API action, wait for the full operation to succeed. For example, the app shell confirms a theme change. Successful reads, navigation, and background work stay quiet.

Use TanStack Vue Query in the page or section that owns the request. This example uses the authenticated [state list](src/locations/states-query.service.ts):

```ts
import { useQuery } from '@tanstack/vue-query'
import { computed, ref } from 'vue'
import { statesQuery } from '../locations/states-query.service'

const page = ref(1)
const { data, isPending, isError, error, refetch } = useQuery(
  computed(() => statesQuery({ page: page.value, size: 10 })),
)
```

Use `isPending` for the initial wait, `isError` for a failure, and `data.items` for a successful result. Bind a retry button to `@click="refetch()"`. Ky and Vue Query do not retry failures automatically. Each page, size, and state filter has its own cache key. The query passes TanStack's abort signal to Ky.

## When to debounce input

If rapid input triggers a request or an expensive calculation, debounce it only when the latest value is enough. For example, update a search field immediately, but send the search request only after the user pauses.

- Restart the delay after each input change. Use the latest value when the delay ends.
- Cancel the timer when the component unmounts. Ignore results from requests for an obsolete input value.
- Keep explicit actions such as form submission immediate. If every event matters, process each event.

## File names

- Use `PascalCase.<role>.vue` for Vue files. Use one role: `atom`, `molecule`, `organism`, `page`, or `layout`. Omit `.component`.
- Keep shared components in their atomic directories, for example `components/atoms/BaseIcon.atom.vue`. Use names such as `Landing.page.vue` and `AppShell.layout.vue` for pages and layouts.
- Use `kebab-case.<role>.ts` for TypeScript services, domain models, and data transfer objects (DTOs). Examples: `theme.service.ts`, `quote-request.model.ts`, and `create-quote-request.dto.ts`.
- Place each DTO directly in its owner's `dto/` directory: `src/<owner>/dto/*.dto.ts`.
- Use `.dto.ts` for API data. When direction matters, include `request` or `response` in the name. Export the type in PascalCase with a `Dto` suffix, for example `CreateQuoteRequestDto` or `CreateQuoteResponseDto`.
- Place each distinct domain model directly in its owner's `model/` directory: `src/<owner>/model/*.model.ts`. If the frontend can use the DTO directly, use that type.
- Keep conventional names such as `App.vue`, `main.ts`, `router.ts`, `index.ts`, and `vite.config.ts`.

### Component names in scripts and templates

- In `<script setup>` and TypeScript modules, import each Vue component with its PascalCase name. Use the same name for its template tag.
- For atoms, molecules, and organisms, use the filename stem before the first dot. For example, import `BaseIcon.atom.vue` as `BaseIcon` and use `<BaseIcon />`.
- For pages and layouts, include `Page` or `Layout` in the import name. Import `Landing.page.vue` as `LandingPage` and `AppShell.layout.vue` as `AppShellLayout`.
- For a global component, use its registered PascalCase name in templates.

### Component props

Declare Vue props in camelCase, such as `deferMs`. Pass them as kebab-case attributes in templates, such as `<LoadingSpinner :defer-ms="0" />`. Keep `vue/prop-name-casing` active. Rename a nonconforming prop instead of suppressing the rule.

## Design

Use [IBM Carbon](https://carbondesignsystem.com/) as the visual reference. [`design-system-tokens.css`](src/styles/design-system-tokens.css) defines shared design values. [`design-system-defaults.css`](src/styles/design-system-defaults.css) defines document defaults and the local IBM Plex Sans font.
Use relative units for all UI lengths, including borders, focus outlines, and breakpoints. Never use `px`. Use existing design tokens where they fit.
Use scoped CSS for component styles. Do not use inline `style`, `:style`, or `v-bind:style` attributes.
If a component needs a local CSS variable, expose only one. Name it `--<purpose>-<component-name>-local`. Use kebab-case for the component name.
Place the component root selector first in `<style scoped>`. Declare the variable first in that selector.
For a parent override, give the child component a class. Target that class in the parent's scoped CSS.
For example, `BaseIcon` uses `--size-base-icon-local` for both dimensions. `AppShellLayout` overrides it only for the wordmark icon.

`AppShellLayout` uses the full width with a `--sm-s3` gutter (0.75rem by default) on each side of the header and main content. Set `--sm-shell-gutter` to override it.
The [navigation sidebar](src/components/organisms/NavigationSidebar.organism.vue) links to Home. It collapses to a 3rem icon rail and starts compact on screens up to 40rem wide.
Use `--sm-sidebar-width` to change the expanded width (13rem by default). Add links to named Vue routes as pages become available.
Keep future shadcn-vue adaptations inside SolarMatch components. The scaffold does not require Tailwind.

Theme and role are independent root attributes. The service reads only `solarmatch.theme` from local storage. Without a valid saved choice, it uses System. System mode follows the browser; an explicit choice persists across reloads.
The default role is neutral. `data-role="homeowner"` selects green; `data-role="installer"` selects blue. A role accent never grants access.
Use motion only for a pending spinner. Respect reduced motion. Keep each collection's loading, empty, and error states together.

Mount [`LoadingSpinner`](src/components/atoms/LoadingSpinner.atom.vue) with `<LoadingSpinner v-if="isLoading" />`. The atom displays a circular spinner and the localized status “Loading” 200 ms after mount. To change the delay, pass the numeric `deferMs` prop. Use `:defer-ms="0"` for immediate display. If the parent removes the atom before the delay ends, the atom cancels the timer. With reduced motion, the ring stays still.

Validate forms on submit. Display identified errors below the corresponding field. Preserve the draft after a failed request.

The interface glyphs come from [IBM Carbon Icons](https://github.com/carbon-design-system/carbon/tree/main/packages/icons) (Apache-2.0).
