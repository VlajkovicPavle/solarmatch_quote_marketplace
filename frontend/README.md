# SolarMatch frontend

The Vue 3 client requires a session for `/` and `/projects`. Homeowners see their own projects. Installers browse open projects. Signed-out visitors go to `/sign-in`, which provides the login and registration forms. In the shell header, a vertical divider separates the brand from the signed-in visitor’s full name in semibold text. A centered dot separates the name from the role label. A house icon follows **Homeowner**, and a hard hat icon follows **Installer**. The **Log out** button sits beside the theme selector on the right. The header wraps on narrow screens.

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

- [`main.ts`](src/main.ts) installs the English catalog, router, and global styles. The [router](src/router/router.ts) combines feature page routes and redirects unknown URLs to Home.
- [`App.vue`](src/App.vue) hosts the root `RouterView` and the global toaster. The unnamed `/` route loads [`AppShell.layout.vue`](src/components/templates/AppShell.layout.vue). Its `main` contains the Home, Projects, and Quotes views. The top-level [`SignIn` page](src/components/pages/auth/SignIn.page.vue) provides its own `main` without the shell header or sidebar.
- Use [`PageContentLayout`](src/components/templates/PageContent.layout.vue) for every routed page, with or without the app shell. Pass localized text through the required `title` and optional `subtitle` string props. The `intro` slot overrides the subtitle when a page needs custom markup. Put the page content in the default slot. The standard top gap is `1rem`. The title aligns with the top of the illustration.
- The [theme model](src/theme/model/theme.model.ts) defines the choices and default. The [theme service](src/theme/theme.service.ts) owns the theme state, saved choice, and root `data-theme` attribute. `main.ts` initializes it before mount, even if the layout has no theme selector.
- The app shell passes the full name (or `null`), account role, and logout request state to [`AppHeader`](src/components/organisms/AppHeader.organism.vue). The header displays the brand and [`ThemeSelect`](src/components/molecules/ThemeSelect.molecule.vue). `ThemeSelect` reads `theme` and calls `selectTheme` directly on the theme service. The header shows the name, role, and logout control only when the name is not `null`. The shell handles logout.
- Use the [atomic design rule](#atomic-design-rule) for component placement. Atoms provide controls; molecules combine controls; organisms present a section. Templates define layouts, and pages provide content for routes. Presentational components receive props and emit actions. For stateful forms, follow the [form state rule](#form-state).
- Layouts belong in [`src/components/templates/`](src/components/templates/). Routed pages belong in [`src/components/pages/`](src/components/pages/). Auth pages use `components/pages/auth/`, and auth forms use [`components/organisms/auth/`](src/components/organisms/auth/). Each feature owns its page routes and API contracts. Shared route names belong in [`src/router/`](src/router/).
- [`i18n/en.ts`](src/i18n/en.ts) owns English UI text, including accessible names.

### Page header and spacing rule

- Use `PageContentLayout` for the page title. It renders [`PageIntro`](src/components/organisms/PageIntro.organism.vue). Keep the title at the top of the row when adjacent controls are taller. For an illustrated header, pass `illustrated` to the layout. Below `40rem` of header width, the text uses the full row.
- Let `AppShellLayout` supply the outer gutter for shell pages. Its default is `1rem` on all sides. Do not add that gutter again on a page or table.
- If content follows the intro, let `PageContentLayout` supply the `1rem` gap (`--sm-s4`). Measure from the bottom of the entire intro, including its illustration. Keep this gap out of individual titles, tables, and pages.
- After a change to the header or page layout, check the rendered page at wide and narrow widths. Verify the intro gap and the shell gutter separately. For an illustrated page, check both the visible and hidden illustration states.

Use the optional `action` slot on `PageContentLayout` for one primary action. Pass a `BaseButton` with a localized label and a page-owned handler. The button sits beside the title and wraps below it when space is limited. If the page has no primary action, omit the slot.

Use the `toolbar` slot for related detail actions beside the page title. Pass its target selector to `BaseDetail` through `actionsTarget` to keep the buttons connected to the detail form.

## Form state

Group related Vue form fields and local status flags in one `reactive()` object. For example, use `form.email`, `form.password`, and `form.pending` instead of a separate `ref()` for each value. Send only the API request fields to the service.

For each new or refactored stateful form, put its TypeScript composable in `frontend/src/<feature>/form/`. Create the draft and local status inside the function so each form instance has independent state. The composable owns validation, error visibility, option queries, retry actions, and submission when applicable. It can call other composables and services. Keep the `.vue` file in its [atomic component layer](#atomic-design-rule). It owns field order, labels, control attributes, and component events.

Keep custom field checks in [`field-validators.ts`](src/utils/field-validators.ts). Form composables select the checks and control feedback. Quote components share the [editable field order](src/quotes/quote-display-fields.ts). Validation and draft reset do not use that order.

For example, [`useProjectDraftForm`](src/projects/form/use-project-draft-form.ts) owns the selected state, roof options, and field feedback. It uses [`useStatePicker`](src/locations/use-state-picker.ts) for state search and pagination. [`useRegisterForm`](src/auth/form/use-register-form.ts) owns the registration draft, submission, and feedback. The registration component emits `registered` after success.

### Backend catalog selections

If a select or autoselect accepts only backend catalog options, use the selected value directly. Do not add a form validator for that value. For example, the project form validates the ZIP code that the user types. It accepts the state and roof type from their catalogs. The backend remains responsible for validation on submission.

### Detail forms

Supply a localized `title` and typed [`DetailRow<Key>`](src/details/model/detail-row.model.ts) rows to [`BaseDetail`](src/components/organisms/BaseDetail.organism.vue). Each row has a unique string `key`, a `label`, and a formatted `displayValue`. Use `sectionTitle` for a group name such as “Location”. Each label sits above its value. The containing layout controls the card width. Wide cards show two fields per row; narrow cards stack them. Use `fullWidth: true` for a long field, such as a quote message. The header contains **Edit** in view mode and **Cancel** and **Save** in edit mode.

Provide an `editor-<key>` slot for each editable row. The slot receives `row`, `inputId`, and `feedbackId`. Give the editor control the `inputId` to connect it to the visible label. Rows without a slot remain read-only. Without editor slots, the component omits **Edit**.

Mount editor controls only in edit mode. Use the full column width and `--field-height-base-detail-local` to match the view value. The form gives focus to the first editor on **Edit** and returns focus to **Edit** when edit mode ends. Native controls keep their keyboard behavior.

For inline validation, use the optional `feedback-<key>` slot in both modes. Reserve space for the localized message with `visibility: hidden` while the input is valid. Connect the input to the visible error with `aria-describedby`.

The caller controls `editing` and handles `edit`, `save`, and `cancel`. Keep the draft, validation, data mapping, and persistence in the caller. For an asynchronous save, pass `pending` until the request ends. This disables the form controls and blocks another submission.

### Detail with a related table

[`DetailWithTable`](src/components/organisms/DetailWithTable.organism.vue) places the `detail` slot above a named section with a `table` slot. Pass the localized section heading as `tableTitle`. Both slots use the same available width. A wide table scrolls within its section.

The page supplies the table, its columns, and its empty state. Use the `row-actions` slot on [`BaseTable`](src/components/atoms/BaseTable.atom.vue) for actions such as **View** or **Accept**. The slot supplies the current `row`; the page owns the permissions, confirmation, and action handlers.

## Sessions and route access

Declare page routes in `src/<feature>/<feature>-routes.ts`. Keep route props with their page records. Use a name from [`RouteName`](src/router/model/route-name.model.ts), a path, and a lazy component import. Check the array with `satisfies PageRoute[]`.

Import each feature's routes into [`router.ts`](src/router/router.ts). Place [Home](src/home/home-routes.ts), [Projects](src/projects/projects-routes.ts), and [Quotes](src/quotes/quotes-routes.ts) under the shell's `children`. Home uses the empty child path, so it opens at `/`. Place standalone routes such as [Sign-in](src/auth/auth-routes.ts) at the top level before the catch-all redirect.

Pages and API endpoints require a session by default. The only public page is `/sign-in`, which also contains the registration form. The [API route catalog](src/api/api-routes.ts) marks login, registration, and CSRF with `public: true`. Home accepts either account role.

Below the shared Home title, **From rooftop to quote**, the [marketplace guide](src/components/organisms/home/MarketplaceGuide.organism.vue) spans the full content width. The tinted blueprint grid centers the solar array in a shallow 4:1 frame and preserves its proportions. Three numbered steps follow: **Post a project**, **Receive quotes**, and **Compare offers**. On narrow screens, the steps form a single column.

Before entry to a protected route, the router checks the shared account query. If there is no cached result, it waits for `GET /me/v1`. The [session guard](src/router/session.guard.ts) accepts either role and does not redirect installers from `/projects`. A `401` sends the visitor to `/sign-in` before the header, sidebar, or page appears. Direct visits to `/sign-in` skip the account check. Django enforces access on every protected API operation.

The [sign-in page](src/components/pages/auth/SignIn.page.vue) centers one visible form and shows login by default at `/sign-in`. **Create an account** opens `/sign-in#register`. **Log in** and successful registration open `/sign-in#login`. Both links preserve the form drafts. Short screens can scroll to the end of the form.

Both forms share a decorative [solar array](src/assets/solar-array.svg) at the lower right. The illustration uses the neutral line color in each theme. On narrow screens, it sits below the form.

The [login form](src/components/organisms/auth/LoginForm.organism.vue) calls the login service, which clears the cached account after success. The form then opens the home page without a success toast.

The [registration form](src/components/organisms/auth/RegisterForm.organism.vue) calls the [user service](src/auth/user.service.ts) with a [typed request](src/auth/dto/register-request.dto.ts). Only an installer can supply an optional company name. The form sends the exact password. After a `201`, it clears the password and shows one success toast. The page returns to the login form. Registration does not start a session. A failed request keeps the registration form open and preserves the draft.

The [user service](src/auth/user.service.ts) and Vue Query plugin share one [query client](src/api/query-client.service.ts). Only the account query uses `staleTime: Infinity` and `gcTime: Infinity`. Route changes reuse the result, including an anonymous result. A browser reload clears this in-memory cache. The shell uses the same result for the header without another request. If the account check fails, the shell offers **Retry** without the header, sidebar, or protected page. If the retry returns an account, the shell shows the requested page. If it returns `null`, the shell redirects to `/sign-in`.

The [AccountLogout molecule](src/components/molecules/AccountLogout.molecule.vue) emits a logout action. The shell calls the user service, which sends a CSRF-protected `POST /logout/v1`. A `204` ends the session. A `401` means the session already ended. In either case, the service cancels any active account query and sets the cached account to `null`. The shell shows one success toast and replaces the current page with `/sign-in`. Other failures preserve the cached account, use the shared request error toast, and leave **Log out** available for another attempt.

## API requests

Declare each frontend API path in `src/<feature>/<feature>-api-routes.ts`, relative to `appConfig.apiPrefix`. Keep path parameters and public access flags with the path. Import each feature catalog into [`API_ROUTES`](src/api/api-routes.ts) and use a unique key for each endpoint. The catalogs belong to [Auth](src/auth/auth-api-routes.ts), [Projects](src/projects/projects-api-routes.ts), [Quotes](src/quotes/quotes-api-routes.ts), and [Locations](src/locations/locations-api-routes.ts).

The [Ky client](src/api/api-client.service.ts) exposes `client.get`, `client.post`, `client.put`, and `client.delete` directly. Use `API_ROUTES` in callers. For project edits and deletions, call `.path(projectId)`.

Use the endpoint's `.path` for requests and query keys. For example, use `client.get(API_ROUTES.states.path, { searchParams, signal })`. The [state list request DTO](src/locations/dto/state-list-request.dto.ts) defines the query parameters. Pass request bodies as `json`. For an empty success response, await the request directly.

The [projects query](src/projects/projects-query.service.ts) separates cached pages by endpoint, session role, account ID, page, and size. Installer queries also distinguish the state filter. The [project service](src/projects/projects.service.ts) sends `page` and `size` to `GET /v1/projects`. Only installer requests can include `state`. The [response schema](src/projects/dto/project-list-response.dto.ts) requires the expected session role, even for an empty page.

The [Projects page](src/components/pages/projects/Projects.page.vue) reads the account ID from the shared account query without another `GET /me/v1` request. Without an account, it sends no projects request. The `page` query parameter defaults to 1. Each page contains up to ten projects and stays fresh for one minute. If a request fails, the table shows the last available rows with a notice. If no rows are available, the table shows an error and offers **Retry**.

The Projects page uses the shared solar array illustration beside its title. The table fills the space below the heading within the shell's content gutter. Long lists scroll inside the table. The pagination controls stay at the bottom. On narrow screens, the table scrolls horizontally.

Each row has a **View** button that opens the [Project Details page](src/components/pages/projects/ProjectDetails.page.vue) at `/projects/:projectId/details`. The page selects the row from the account's list cache and passes it to the detail component for that role. On a cache miss, it requests the source project list page. A visible project loads its quote table separately. **Back to projects** restores the page and state filter. If the project is absent, the back button remains available.

Installers can select or clear a state on **Open projects**. Either change returns to page 1. The [installer detail component](src/components/organisms/projects/InstallerProjectDetail.organism.vue) shows read-only rows for the project ID, revision, ZIP code, state, roof type, and average monthly electric bill. The installer response excludes the street address and homeowner note. See the [backend visibility contract](../backend/marketplace/projects/README.md#read-projects).

For homeowners, **Edit** and **Delete** appear beside the title of an open project. Closed projects are read-only. **Edit** activates the [field editors](src/components/molecules/projects/ProjectFieldEditor.molecule.vue) in the same detail rows. The project ID, revision, and status remain read-only. **Cancel** restores the displayed values. **Save** sends all editable fields and the selected revision in the PUT body. **Delete** requires confirmation and sends the selected revision in the DELETE query without a body. See the [project write contract](../backend/marketplace/projects/README.md#create-edit-or-delete).

A list refresh does not replace the revision in the [homeowner detail component](src/components/organisms/projects/HomeownerProjectDetail.organism.vue). A pending write blocks repeat submissions. Failed edits keep the draft. After a conflict, return to the list and select **View** again to review the current row. A successful edit or deletion shows one success toast and returns to the source list page. The list refreshes for that homeowner account.

For homeowners, **Create project** opens a [draft dialog](src/components/organisms/projects/CreateProjectDialog.organism.vue). It collects the street address, ZIP code, state, average monthly electric bill, roof type, and optional note.

The [state autoselect](src/components/atoms/BaseAutoselect.atom.vue) requests the first [state catalog](../backend/marketplace/locations/README.md) page only when the field opens. The popup opens below the state field and matches its width. Search matches part of a name or code across the full catalog after a short pause. **Next** and **Previous** request individual pages. The selected name and code stay in the draft when the search or page changes.

The roof selector uses the values and labels from [`GET /api/projects/v1/roof-types`](../backend/marketplace/projects/README.md#read-projects). Both fields offer **Retry** after a request failure. Vue Query reuses successful catalog results across dialog visits. Each state page and search has a separate cache entry. Inactive entries expire after the default five minutes.

Registration and the [project draft form](src/projects/form/use-project-draft-form.ts) use the same [field validators](src/utils/field-validators.ts) for the nonblank rule. The project form also uses these validators for ZIP codes, decimal bill amounts, and note length in Unicode code points. The form owns the note limit and localized error messages. It accepts state and roof type selections directly from the backend catalogs.

The draft preserves the ZIP code and bill as text, including leading and trailing zeros. When a text field loses focus, it shows any error below the control. Corrections update the feedback immediately. The bill must be nonnegative and represent whole cents. The note limit is 1,000 characters.

**Create project** checks the draft and identifies missing selections. A valid draft sends one CSRF-protected [`POST /api/homeowner/v1/projects`](../backend/marketplace/projects/README.md#create-edit-or-delete). The session identifies the owner. While the request is pending, the dialog blocks repeat submissions and dismissal. A request failure preserves the draft unless the session expires.

After success, the dialog closes and shows one success toast. The client refreshes the homeowner’s current list page and marks the other cached pages for that account stale. Projects appear in ascending ID order, so the new project can appear on a later page.

The account query and logout handle their own `401` responses. For other protected requests, the [session expiry interceptor](src/api/interceptors/session-expiry.interceptor.ts) sets the cached account to `null` and redirects to `/sign-in` on a `401`. A public login failure does not invalidate the account cache.

For a JSON response, define a Zod Mini schema in the feature's DTO file. Import Zod Mini from `zod/mini`. Derive the DTO type with `z.infer<typeof schema>`. Pass the schema to Ky with `.json(schema)`. Ky returns the validated data or throws `SchemaValidationError` if the JSON does not match. See the [state list DTO](src/locations/dto/state-list-response.dto.ts).

Ky runs the client's `beforeRequest` hooks in array order. The [CSRF interceptor](src/api/interceptors/csrf.interceptor.ts) is first. It reads the current token for each unsafe request, including after login. If the cookie is absent, concurrent unsafe requests share one request for the [CSRF cookie](../backend/users/README.md). That request uses the base transport, so it bypasses the client's hooks.

Ky preserves the HTTP status on `HTTPError`. Use [`getApiErrorDetail(error)`](src/api/api-error-detail.ts) for the backend `code`, `message`, and `reference_id`. If the body is absent or does not match the [error schema](src/api/dto/api-error-response.dto.ts), the helper returns `undefined`.

### Toast notifications

[`App.vue`](src/App.vue) hosts one Vue Sonner display for all routes. The [error interceptor](src/api/interceptors/error-toast.interceptor.ts) shows one toast for each failed Ky request, except cancellations. The current-user and logout requests treat `401` as an anonymous result without an error toast. Other requests retain their normal error behavior. The interceptor uses the validated API message when available, or a localized fallback. The caller still receives the original error. Keep inline field errors and page error states. Do not repeat the request error toast in a component. Invalid JSON and schema mismatches after a successful response fall outside the Ky error hook.

Call [`showToast(type, message)`](src/notifications/toast.service.ts) directly from a component or service. Choose a [`ToastType`](src/notifications/model/toast-type.model.ts): `Error` for red, `Success` for green, or `Warning` for yellow. Each toast has a close button and uses Vue Sonner’s default four-second duration.

Show a success toast only after an asynchronous change that the user requested succeeds. The component or service that owns the action calls `showToast(ToastType.Success, message)` with a localized message that names the result. Synchronous changes, such as theme selection, do not show a toast. Successful reads, navigation, and background work also stay quiet.

**One success confirmation per action:** Show the success toast once. Do not repeat the confirmation in a form, banner, or inline status message. For example, registration shows “Account created” only in the toast. Keep inline validation errors next to the affected fields.

Use TanStack Vue Query in the page or section that owns the request. This example uses the authenticated [state list](src/locations/states-query.service.ts):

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

## Quotes

**Project details** shows a paginated [quote table](src/components/organisms/quotes/QuoteTable.organism.vue) below the project fields. The table fills the remaining height above the bottom gutter. If the fields and table need more space, the page scrolls. Both roles see only offers that installers did not withdraw. Homeowners see offers from all installers for their own project. Installers see only their own offers. Each row has a **View** button that opens the [quote detail page](src/components/pages/quotes/QuoteDetails.page.vue). The table and detail page show the backend's price per watt.

Installers can also open **My quotes** from the sidebar. This list includes their offers across projects, including closed projects. A project filter alone does not hide withdrawn quotes. Only an accepted quote detail requests the street address through the [installer address endpoint](../backend/marketplace/quotes/README.md#installer-routes).

From either table, an installer sees **Edit** and **Withdraw** beside the title of their pending quote. **Edit** opens the offer fields in place. **Cancel** discards the draft. **Save** replaces the offer terms; the backend recalculates the price per watt. **Withdraw** requires confirmation and changes the status to `withdrawn`. The quote disappears from **Project details** but stays in **My quotes** unless a status filter excludes it. Both operations return to the source table after success. Homeowners and installers with nonpending quotes see read-only details.

On an open project, **Create quote** opens the [quote dialog](src/components/organisms/quotes/CreateQuoteDialog.organism.vue). The form submits the offer terms and the project revision the installer reviewed. A successful request closes the dialog, shows one toast, and refreshes the installer's quote list. The installer can submit another offer on the same project. See the [offer contract](../backend/marketplace/quotes/README.md#offer-terms).

## When to debounce input

If rapid input triggers a request or an expensive calculation, debounce it only when the latest value is enough. For example, update a search field immediately, but send the search request only after the user pauses.

- Restart the delay after each input change. Use the latest value when the delay ends.
- Cancel the timer when the component unmounts. Ignore results from requests for an obsolete input value.
- Keep explicit actions such as form submission immediate. If every event matters, process each event.

## File names

- Use `PascalCase.<role>.vue` for Vue files. Use one role: `atom`, `molecule`, `organism`, `page`, or `layout`. Omit `.component`.
- Keep shared components in their atomic directories, for example `components/atoms/BaseIcon.atom.vue`. Use names such as `Home.page.vue` and `AppShell.layout.vue` for pages and layouts.
- Use `kebab-case.<role>.ts` for TypeScript services, domain models, and data transfer objects (DTOs). Examples: `theme.service.ts`, `quote-request.model.ts`, and `create-quote-request.dto.ts`.
- Place each DTO directly in its owner's `dto/` directory: `src/<owner>/dto/*.dto.ts`.
- Use `.dto.ts` for API data. When direction matters, include `request` or `response` in the name. Export the type in PascalCase with a `Dto` suffix, for example `CreateQuoteRequestDto` or `CreateQuoteResponseDto`.
- Place each distinct domain model directly in its owner's `model/` directory: `src/<owner>/model/*.model.ts`. If the frontend can use the DTO directly, use that type.
- Keep conventional names such as `App.vue`, `main.ts`, `index.ts`, and `vite.config.ts`.

### Component names in scripts and templates

- In `<script setup>` and TypeScript modules, import each Vue component with its PascalCase name. Use the same name for its template tag.
- For atoms, molecules, and organisms, use the filename stem before the first dot. For example, import `BaseIcon.atom.vue` as `BaseIcon` and use `<BaseIcon />`.
- For pages and layouts, include `Page` or `Layout` in the import name. Import `Home.page.vue` as `HomePage` and `AppShell.layout.vue` as `AppShellLayout`.
- For a global component, use its registered PascalCase name in templates.

### Component props

Declare Vue props in camelCase, such as `deferMs`. Pass them as kebab-case attributes in templates, such as `<LoadingSpinner :defer-ms="0" />`. Keep `vue/prop-name-casing` active. Rename a nonconforming prop instead of suppressing the rule.

### Shared state and props

If a service or shared query owns a value, use it in the feature component that needs the value. Do not pass that value or its update event through a layout or component whose only task is to forward it. For example, a routed page can read the account ID from the [current-user query](src/auth/user.service.ts). Reuse the same cache entry.

Use direct props and events for presentational children. For example, give `BaseSelect` its value and options. Keep the draft and request status in the [form composable](#form-state). Do not create a service solely to remove a prop.

## Design

### Stable layout rule

Keep existing controls and content in place when a message or other conditional content appears, changes, or disappears. Reserve enough space from the first render for the longest supported message at each screen width.

Exception: the login and registration forms use [`FormFeedback`](src/components/atoms/FormFeedback.atom.vue) for inline errors. Each live region stays in the DOM but occupies no grid row or gap until its form supplies a message. Field feedback appears below the field. Form feedback appears immediately before the submit button.

### Atomic design rule

Place each Vue UI component under `src/components/` in its layer: `atoms/`, `molecules/`, `organisms/`, `templates/`, or `pages/`. Use an optional feature folder **inside** any layer. For example, use `components/pages/auth/SignIn.page.vue` for an auth page or `components/organisms/auth/LoginForm.organism.vue` for an auth form. Shared components can stay directly in their layer, such as `components/atoms/BaseButton.atom.vue`. Keep the application root at `src/App.vue`.

Before you add a UI control, check [`components/atoms/`](src/components/atoms/) for an existing atom. Reuse it wherever the same control appears. If no atom fits a reusable control, create one in that directory. Keep its native behavior and shared styles in the atom. Compose atoms in molecules, organisms, and pages. Do not copy control markup or styles into each caller.

Use [`BaseButton`](src/components/atoms/BaseButton.atom.vue) for actions. Its default type is `button`. Use `type="submit"` for a form submission. Give an icon-only button an accessible name. Use [`BaseTextInput`](src/components/atoms/BaseTextInput.atom.vue) for text fields. The form supplies the label, input type, and autocomplete value.

Use [`BaseSelect`](src/components/atoms/BaseSelect.atom.vue) for a native select control with typed option values and localized labels. Both the registration role selector and the header theme selector use this atom. The theme selector retains its header height and bottom border.

**Async button rule:** Every `BaseButton` that starts or submits an asynchronous action must bind `loading` to that action’s pending state. For example, use `<BaseButton type="submit" :loading="pending">` when the form handles the request. Keep `loading` true until the action succeeds, fails, or ends through cancellation. The atom shows the spinner, sets `aria-busy`, and blocks repeat activation.

Use `disabled` for a separate restriction, such as an invalid form. Do not use `disabled` alone to represent a pending action. If the restriction still applies after the action ends, the button stays disabled.

### Styles

Use [IBM Carbon](https://carbondesignsystem.com/) as the visual reference. [`design-system-tokens.css`](src/styles/design-system-tokens.css) defines shared design values. [`design-system-defaults.css`](src/styles/design-system-defaults.css) defines document defaults and local fonts. Use IBM Plex Mono Medium for the SolarMatch name in the sign-in title and app header. Use IBM Plex Sans for page titles, controls, and body text.
Use relative units for all UI lengths, including borders, focus outlines, and breakpoints. Never use `px`. Use existing design tokens where they fit.
Use scoped CSS for component styles. Do not use inline `style`, `:style`, or `v-bind:style` attributes.
If a component needs a local CSS variable, expose only one. Name it `--<purpose>-<component-name>-local`. Use kebab-case for the component name.
Place the component root selector first in `<style scoped>`. Declare the variable first in that selector.
For a parent override, give the child component a class. Target that class in the parent's scoped CSS.
For example, `BaseIcon` uses `--size-base-icon-local` for both dimensions.

The app header and browser favicon use the same [SolarMatch mark](public/solarmatch-mark.svg): a sun above four tilted panel cells. The square mark has light and dark versions within one SVG. In the header, the adjacent SolarMatch name supplies the accessible text.

`AppShellLayout` uses the full width. Its `main` supplies a `1rem` gutter on all sides for every shell page. Keep this outer padding in the shell. `AppHeader` uses a `0.75rem` side gutter. Set `--sm-shell-gutter` to override both defaults.
The [navigation sidebar](src/components/organisms/NavigationSidebar.organism.vue) displays links in list order for each role. Both the [installer list](src/components/organisms/navigation/installer-navigation.ts) and the [homeowner list](src/components/organisms/navigation/homeowner-navigation.ts) start with Home and Projects. The installer list also includes My quotes. The sidebar toggle saves the expanded or compact state in `sessionStorage` for the current tab. A reload preserves that choice. Without a valid saved choice, the sidebar starts compact (a 3rem icon rail) on screens up to 40rem wide and expanded on wider screens.
Use `--sm-sidebar-width` to change the expanded width (13rem by default). Add links to named Vue routes as pages become available.
Keep future shadcn-vue adaptations inside SolarMatch components. The scaffold does not require Tailwind.

Theme and role are independent root attributes. The service reads only `solarmatch.theme` from local storage. Without a valid saved choice, it uses System. System mode follows the browser; an explicit choice persists across reloads.
The default role is neutral. `data-role="homeowner"` selects green; `data-role="installer"` selects blue. A role accent never grants access.
Use motion only for a pending spinner. Respect reduced motion. Keep each collection's loading, empty, and error states together.

Mount [`LoadingSpinner`](src/components/atoms/LoadingSpinner.atom.vue) with `<LoadingSpinner v-if="isLoading" />`. The atom displays a circular spinner and the localized status “Loading” 200 ms after mount. To change the delay, pass the numeric `deferMs` prop. Use `:defer-ms="0"` for immediate display. If the parent removes the atom before the delay ends, the atom cancels the timer. With reduced motion, the ring stays still.

Validate forms on submit. Display identified errors below the corresponding field. Preserve the draft after a failed request.

The interface glyphs come from [IBM Carbon Icons](https://github.com/carbon-design-system/carbon/tree/main/packages/icons) (Apache-2.0).

### Dialog components

[`BaseDialog`](src/components/molecules/BaseDialog.molecule.vue) adapts the shadcn-vue Dialog with Reka UI. Supply a localized `title`, `description`, and a single `BaseButton` in the `trigger` slot. Put the form in the default slot. To submit it from the `action` slot, pass the form ID and `type="submit"` to the button. Close the dialog through `v-model:open` after successful submission. Cancel, Escape, or an outside click dismisses the dialog.

[`ConfirmDialog`](src/components/molecules/ConfirmDialog.molecule.vue) adapts the shadcn-vue Alert Dialog. Provide the same title, description, and trigger, plus a localized `confirmLabel`. Handle the `confirm` event to apply the action. Cancel receives focus first. Cancel and Escape dismiss without confirmation; an outside click does not dismiss. Both components keep focus inside the open dialog and return focus to its trigger.

The form dialog expands to 40rem. The confirmation dialog expands to 34rem. Both retain side margins on narrow screens. A shaded footer groups the outlined Cancel button with the solid primary action.

### Collection components

- [`BaseTable`](src/components/atoms/BaseTable.atom.vue) adapts the [shadcn-vue table](https://www.shadcn-vue.com/docs/components/table) to SolarMatch styles. Supply `label`, `rows`, `columns`, and a stable `rowKey` function. Columns select row fields by key. The `header` and `cell` slots customize their content. The optional `row-actions` slot adds an actions column.
- Put [`SortHeader`](src/components/molecules/SortHeader.molecule.vue) in the `header` slot for sortable columns. Set `sortDirection` on the active column. Handle `select` in the caller and sort the full collection before pagination. For an API list, request the supported sort from the backend.
- [`PaginationControls`](src/components/molecules/PaginationControls.molecule.vue) takes `page` and `nextPage` and emits `change` with the requested page number. Pass the API's `next_page` directly. A `null` value indicates the last page.
  Place the controls in the table’s optional `footer` slot. The footer centers the pagination controls inside the table frame. A border separates the footer from the scrollable body.
- [`CollectionState`](src/components/molecules/CollectionState.molecule.vue) shows the default slot when ready. It also supports an initial wait, an `empty` slot, an `error` slot, and a `retry` event. The caller owns the data and requests.

For a table, provide the `body-state` slot only during the initial wait, an error, or an empty result. Put `CollectionState` in that slot for an icon and a visible title. Use the `empty` and `error` slots for additional detail. The full-width state cell centers the visible content below the header. The outer border and viewport height stay fixed, even on a short page. Long lists scroll inside the frame with the column headers fixed at the top. Set `--height-base-table-local` on the component to change its height. Keep pagination visible and pass `disabled` while the data is unavailable.
