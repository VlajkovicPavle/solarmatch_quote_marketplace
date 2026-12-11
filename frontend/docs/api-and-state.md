# API and state

## Sessions and route access

Declare page routes in `src/<feature>/<feature>-routes.ts`. Keep route props with their page records. Use a name from [`RouteName`](../src/router/model/route-name.model.ts), a path, and a lazy component import. Check the array with `satisfies PageRoute[]`.

Import each feature's routes into [`router.ts`](../src/router/router.ts). Place [Home](../src/home/home-routes.ts), [Projects](../src/projects/projects-routes.ts), and [Quotes](../src/quotes/quotes-routes.ts) under the shell's `children`. Home uses the empty child path, so it opens at `/`. Place standalone routes such as [Sign-in](../src/auth/auth-routes.ts) at the top level before the catch-all redirect.

Pages and API endpoints require a session by default. The only public page is `/sign-in`, which also contains the registration form. The [API route catalog](../src/api/api-routes.ts) marks login, registration, and CSRF with `public: true`. Home accepts either account role.

Before entry to a protected route, the router checks the shared account query. If there is no cached result, it waits for `GET /me/v1`. The [session guard](../src/router/session.guard.ts) accepts either role and does not redirect installers from `/projects`. A `401` sends the visitor to `/sign-in` before the header, sidebar, or page appears. Direct visits to `/sign-in` skip the account check. Django enforces access on every protected API operation.

The [user service](../src/auth/user.service.ts) and Vue Query plugin share one [query client](../src/api/query-client.service.ts). Only the account query uses `staleTime: Infinity` and `gcTime: Infinity`. Route changes reuse the result, including an anonymous result. A browser reload clears this in-memory cache. The shell uses the same result for the header without another request. If the account check fails, the shell offers **Retry** without the header, sidebar, or protected page. If the retry returns an account, the shell shows the requested page. If it returns `null`, the shell redirects to `/sign-in`.

The [AccountLogout molecule](../src/components/molecules/AccountLogout.molecule.vue) emits a logout action. The shell calls the user service, which sends a CSRF-protected `POST /logout/v1`. A `204` ends the session. A `401` means the session already ended. In either case, the service cancels any active account query and sets the cached account to `null`. The shell shows one success toast and replaces the current page with `/sign-in`. Other failures preserve the cached account, use the shared request error toast, and leave **Log out** available for another attempt.

## API requests

Declare each frontend API path in `src/<feature>/<feature>-api-routes.ts`, relative to `appConfig.apiPrefix`. Keep path parameters and public access flags with the path. Import each feature catalog into [`API_ROUTES`](../src/api/api-routes.ts) and use a unique key for each endpoint. The catalogs belong to [Auth](../src/auth/auth-api-routes.ts), [Projects](../src/projects/projects-api-routes.ts), [Quotes](../src/quotes/quotes-api-routes.ts), and [Locations](../src/locations/locations-api-routes.ts).

The [Ky client](../src/api/api-client.service.ts) exposes `client.get`, `client.post`, `client.put`, and `client.delete` directly. Use `API_ROUTES` in callers. For project edits and deletions, call `.path(projectId)`.

Use the endpoint's `.path` for requests and query keys. For example, use `client.get(API_ROUTES.states.path, { searchParams, signal })`. The [state list request DTO](../src/locations/dto/state-list-request.dto.ts) defines the query parameters. Pass request bodies as `json`. For an empty success response, await the request directly.

For a JSON response, define a Zod Mini schema in the feature's DTO file. Import Zod Mini from `zod/mini`. Derive the DTO type with `z.infer<typeof schema>`. Pass the schema to Ky with `.json(schema)`. Ky returns the validated data or throws `SchemaValidationError` if the JSON does not match. See the [state list DTO](../src/locations/dto/state-list-response.dto.ts).

Ky runs the client's `beforeRequest` hooks in array order. The [CSRF interceptor](../src/api/interceptors/csrf.interceptor.ts) is first. It reads the current token for each unsafe request, including after login. If the cookie is absent, concurrent unsafe requests share one request for the [CSRF cookie](../../backend/users/README.md). That request uses the base transport, so it bypasses the client's hooks.

Ky preserves the HTTP status on `HTTPError`. Use [`getApiErrorDetail(error)`](../src/api/api-error-detail.ts) for the backend `code`, `message`, and `reference_id`. If the body is absent or does not match the [error schema](../src/api/dto/api-error-response.dto.ts), the helper returns `undefined`.

## Session expiry

The account query and logout handle their own `401` responses. For other protected requests, the [session expiry interceptor](../src/api/interceptors/session-expiry.interceptor.ts) sets the cached account to `null` and redirects to `/sign-in` on a `401`. A public login failure does not invalidate the account cache.

## Query state

The [projects query](../src/projects/projects-query.service.ts) separates cached pages by endpoint, session role, account ID, page, and size. Installer queries also distinguish the state filter. The [project service](../src/projects/projects.service.ts) sends `page` and `size` to `GET /v1/projects`. Only installer requests can include `state`. The [response schema](../src/projects/dto/project-list-response.dto.ts) requires the expected session role, even for an empty page.

Both roles use the same `GET /v1/projects/{id}` query for project detail. Its cache key includes the endpoint, role, and account ID. Homeowner quote acceptance uses the same detail query to check project status.

Use TanStack Vue Query in the page or section that owns the request. This example uses the authenticated [state list](../src/locations/states-query.service.ts):

```ts
import { useQuery } from '@tanstack/vue-query'
import { computed, ref } from 'vue'
import {
  DEFAULT_PAGE_SIZE,
  FIRST_PAGE,
} from '../collections/pagination-defaults'
import { statesQuery } from '../locations/states-query.service'

const page = ref(FIRST_PAGE)
const { data, isPending, isError, error, refetch } = useQuery(
  computed(() => statesQuery({ page: page.value, size: DEFAULT_PAGE_SIZE })),
)
```

Use `isPending` for the initial wait, `isError` for a failure, and `data.items` for a successful result. Bind a retry button to `@click="refetch()"`. Ky and Vue Query do not retry failures automatically. Each page, size, and state filter has its own cache key. The query passes TanStack's abort signal to Ky.

## Toast notifications

[`App.vue`](../src/App.vue) hosts one Vue Sonner display for all routes. The [error interceptor](../src/api/interceptors/error-toast.interceptor.ts) shows one toast for each failed Ky request, except cancellations. The current-user and logout requests treat `401` as an anonymous result without an error toast. Other requests retain their normal error behavior. The interceptor uses the validated API message when available, or a localized fallback. The caller still receives the original error. Keep inline field errors and page error states. Do not repeat the request error toast in a component. Invalid JSON and schema mismatches after a successful response fall outside the Ky error hook.

Call [`showToast(type, message)`](../src/notifications/toast.service.ts) directly from a component or service. Choose a [`ToastType`](../src/notifications/model/toast-type.model.ts): `Error` for red, `Success` for green, or `Warning` for yellow. Each toast has a close button and uses Vue Sonner’s default four-second duration.

Show a success toast only after an asynchronous change that the user requested succeeds. The component or service that owns the action calls `showToast(ToastType.Success, message)` with a localized message that names the result. Synchronous changes, such as theme selection, do not show a toast. Successful reads, navigation, and background work also stay quiet.

**One success confirmation per action:** Show the success toast once. Do not repeat the confirmation in a form, banner, or inline status message. For example, registration shows “Account created” only in the toast. Keep inline validation errors next to the affected fields.
