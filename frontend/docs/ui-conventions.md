# UI conventions

## Layout

- [`main.ts`](../src/main.ts) installs the English catalog, router, and global styles. The [router](../src/router/router.ts) combines feature page routes and redirects unknown URLs to Home.
- [`App.vue`](../src/App.vue) hosts the root `RouterView` and the global toaster. The unnamed `/` route loads [`AppShell.layout.vue`](../src/components/templates/AppShell.layout.vue). Its `main` contains the Home, Projects, and Quotes views. The top-level [`SignIn` page](../src/components/pages/auth/SignIn.page.vue) provides its own `main` without the shell header or sidebar.
- Use [`PageContentLayout`](../src/components/templates/PageContent.layout.vue) for every routed page, with or without the app shell. Pass localized text through the required `title` and optional `subtitle` string props. The `intro` slot overrides the subtitle when a page needs custom markup. Put the page content in the default slot. The standard top gap is `1rem`. The title aligns with the top of the illustration.
- The [theme model](../src/theme/model/theme.model.ts) defines the choices and default. The [theme service](../src/theme/theme.service.ts) owns the theme state, saved choice, and root `data-theme` attribute. `main.ts` initializes it before mount, even if the layout has no theme selector.
- The app shell passes the full name (or `null`), account role, and logout request state to [`AppHeader`](../src/components/organisms/AppHeader.organism.vue). The header displays the brand and [`ThemeSelect`](../src/components/molecules/ThemeSelect.molecule.vue). `ThemeSelect` reads `theme` and calls `selectTheme` directly on the theme service. The header shows the name, role, and logout control only when the name is not `null`. The shell handles logout.
- Use the [atomic design rule](#atomic-design-rule) for component placement. Atoms provide controls; molecules combine controls; organisms present a section. Templates define layouts, and pages provide content for routes. Presentational components receive props and emit actions. For stateful forms, follow the [form state rule](#form-state).
- Layouts belong in [`src/components/templates/`](../src/components/templates/). Routed pages belong in [`src/components/pages/`](../src/components/pages/). Auth pages use `components/pages/auth/`, and auth forms use [`components/organisms/auth/`](../src/components/organisms/auth/). Each feature owns its page routes and API contracts. Shared route names belong in [`src/router/`](../src/router/).
- [`i18n/en.ts`](../src/i18n/en.ts) owns English UI text, including accessible names.

### Page header and spacing rule

- Use `PageContentLayout` for the page title. It renders [`PageIntro`](../src/components/organisms/PageIntro.organism.vue). Keep the title at the top of the row when adjacent controls are taller. For an illustrated header, pass `illustrated` to the layout. Below `40rem` of header width, the text uses the full row.
- Let `AppShellLayout` supply the outer gutter for shell pages. Its default is `1rem` on all sides. Do not add that gutter again on a page or table.
- If content follows the intro, let `PageContentLayout` supply the `1rem` gap (`--sm-s4`). Measure from the bottom of the entire intro, including its illustration. Keep this gap out of individual titles, tables, and pages.
- After a change to the header or page layout, check the rendered page at wide and narrow widths. Verify the intro gap and the shell gutter separately. For an illustrated page, check both the visible and hidden illustration states.

Use the optional `action` slot on `PageContentLayout` for one primary action. Pass a `BaseButton` with a localized label and a page-owned handler. The button sits beside the title and wraps below it when space is limited. If the page has no primary action, omit the slot.

Use the `toolbar` slot for related detail actions beside the page title. Pass its target selector to `BaseDetail` through `actionsTarget` to keep the buttons connected to the detail form.

## Form state

Group related Vue form fields and local status flags in one `reactive()` object. For example, use `form.email`, `form.password`, and `form.pending` instead of a separate `ref()` for each value. Send only the API request fields to the service.

For each new or refactored stateful form, put its TypeScript composable in `frontend/src/<feature>/form/`. Create the draft and local status inside the function so each form instance has independent state. The composable owns validation, error visibility, option queries, retry actions, and submission when applicable. It can call other composables and services. Keep the `.vue` file in its [atomic component layer](#atomic-design-rule). It owns field order, labels, control attributes, and component events.

Keep custom field checks in [`field-validators.ts`](../src/utils/field-validators.ts). Form composables select the checks and control feedback. Quote components share the [editable field order](../src/quotes/quote-display-fields.ts). Validation and draft reset do not use that order.

For example, [`useProjectDraftForm`](../src/projects/form/use-project-draft-form.ts) owns the selected state, roof options, and field feedback. It uses [`useStatePicker`](../src/locations/use-state-picker.ts) for state search and pagination. [`useRegisterForm`](../src/auth/form/use-register-form.ts) owns the registration draft, submission, and feedback. The registration component emits `registered` after success.

### Backend catalog selections

If a select or autoselect accepts only backend catalog options, use the selected value directly. Do not add a form validator for that value. For example, the project form validates the ZIP code that the user types. It accepts the state and roof type from their catalogs. The backend remains responsible for validation on submission.

### Detail forms

Supply a localized `title` and typed [`DetailRow<Key>`](../src/details/model/detail-row.model.ts) rows to [`BaseDetail`](../src/components/organisms/BaseDetail.organism.vue). Each row has a unique string `key`, a `label`, and a formatted `displayValue`. Use `sectionTitle` for a group name such as “Location”. Each label sits above its value. The containing layout controls the card width. Wide cards show two fields per row; narrow cards stack them. Use `fullWidth: true` for a long field, such as a quote message. The header contains **Edit** in view mode and **Cancel** and **Save** in edit mode.

Provide an `editor-<key>` slot for each editable row. The slot receives `row`, `inputId`, and `feedbackId`. Give the editor control the `inputId` to connect it to the visible label. Rows without a slot remain read-only. Without editor slots, the component omits **Edit**.

Mount editor controls only in edit mode. Use the full column width and `--field-height-base-detail-local` to match the view value. The form gives focus to the first editor on **Edit** and returns focus to **Edit** when edit mode ends. Native controls keep their keyboard behavior.

For inline validation, use the optional `feedback-<key>` slot in both modes. Reserve space for the localized message with `visibility: hidden` while the input is valid. Connect the input to the visible error with `aria-describedby`.

The caller controls `editing` and handles `edit`, `save`, and `cancel`. Keep the draft, validation, data mapping, and persistence in the caller. For an asynchronous save, pass `pending` until the request ends. This disables the form controls and blocks another submission.

### Detail with a related table

[`DetailWithTable`](../src/components/organisms/DetailWithTable.organism.vue) places the `detail` slot above a named section with a `table` slot. Pass the localized section heading as `tableTitle`. Both slots use the same available width. A wide table scrolls within its section.

The page supplies the table, its columns, and its empty state. For detail navigation, pass `rowLink` to [`BaseTable`](../src/components/atoms/BaseTable.atom.vue). Return the detail route and a localized `aria-label` for each row. The native link covers the data row without replacing its table cells. Hover highlights the row. Tab moves focus to the link and shows a row outline. Enter opens the detail page. Do not place other controls in a linked row. Put actions such as **Accept** on the detail page.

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

If a service or shared query owns a value, use it in the feature component that needs the value. Do not pass that value or its update event through a layout or component whose only task is to forward it. For example, a routed page can read the account ID from the [current-user query](../src/auth/user.service.ts). Reuse the same cache entry.

Use direct props and events for presentational children. For example, give `BaseSelect` its value and options. Keep the draft and request status in the [form composable](#form-state). Do not create a service solely to remove a prop.

## Design

### Stable layout rule

Keep existing controls and content in place when a message or other conditional content appears, changes, or disappears. Reserve enough space from the first render for the longest supported message at each screen width.

Exception: the login and registration forms use [`FormFeedback`](../src/components/atoms/FormFeedback.atom.vue) for inline errors. Each live region stays in the DOM but occupies no grid row or gap until its form supplies a message. Field feedback appears below the field. Form feedback appears immediately before the submit button.

### Atomic design rule

Place each Vue UI component under `src/components/` in its layer: `atoms/`, `molecules/`, `organisms/`, `templates/`, or `pages/`. Use an optional feature folder **inside** any layer. For example, use `components/pages/auth/SignIn.page.vue` for an auth page or `components/organisms/auth/LoginForm.organism.vue` for an auth form. Shared components can stay directly in their layer, such as `components/atoms/BaseButton.atom.vue`. Keep the application root at `src/App.vue`.

Before you add a UI control, check [`components/atoms/`](../src/components/atoms/) for an existing atom. Reuse it wherever the same control appears. If no atom fits a reusable control, create one in that directory. Keep its native behavior and shared styles in the atom. Compose atoms in molecules, organisms, and pages. Do not copy control markup or styles into each caller.

Use [`BaseButton`](../src/components/atoms/BaseButton.atom.vue) for actions. Its default type is `button`. Use `type="submit"` for a form submission. Give an icon-only button an accessible name. Use [`BaseTextInput`](../src/components/atoms/BaseTextInput.atom.vue) for text fields. The form supplies the label, input type, and autocomplete value.

Use [`BaseSelect`](../src/components/atoms/BaseSelect.atom.vue) for a native select control with typed option values and localized labels. Both the registration role selector and the header theme selector use this atom. The theme selector retains its header height and bottom border.

**Async button rule:** Every `BaseButton` that starts or submits an asynchronous action must bind `loading` to that action’s pending state. For example, use `<BaseButton type="submit" :loading="pending">` when the form handles the request. Keep `loading` true until the action succeeds, fails, or ends through cancellation. The atom shows the spinner, sets `aria-busy`, and blocks repeat activation.

Use `disabled` for a separate restriction, such as an invalid form. Do not use `disabled` alone to represent a pending action. If the restriction still applies after the action ends, the button stays disabled.

### Styles

Use [IBM Carbon](https://carbondesignsystem.com/) as the visual reference. [`design-system-tokens.css`](../src/styles/design-system-tokens.css) defines shared design values. [`design-system-defaults.css`](../src/styles/design-system-defaults.css) defines document defaults and local fonts. Use IBM Plex Mono Medium for the SolarMatch name in the sign-in title and app header. Use IBM Plex Sans for page titles, controls, and body text.
Use relative units for all UI lengths, including borders, focus outlines, and breakpoints. Never use `px`. Use existing design tokens where they fit.
Use scoped CSS for component styles. Do not use inline `style`, `:style`, or `v-bind:style` attributes.
If a component needs a local CSS variable, expose only one. Name it `--<purpose>-<component-name>-local`. Use kebab-case for the component name.
Place the component root selector first in `<style scoped>`. Declare the variable first in that selector.
For a parent override, give the child component a class. Target that class in the parent's scoped CSS.
For example, `BaseIcon` uses `--size-base-icon-local` for both dimensions.

The app header and browser favicon use the same [SolarMatch mark](../public/solarmatch-mark.svg): a sun above four tilted panel cells. The square mark has light and dark versions within one SVG. In the header, the adjacent SolarMatch name supplies the accessible text.

`AppShellLayout` uses the full width. Its `main` supplies a `1rem` gutter on all sides for every shell page. Keep this outer padding in the shell. `AppHeader` uses a `0.75rem` side gutter. Set `--sm-shell-gutter` to override both defaults.
The [navigation sidebar](../src/components/organisms/NavigationSidebar.organism.vue) displays links in list order for each role. Both the [installer list](../src/components/organisms/navigation/installer-navigation.ts) and the [homeowner list](../src/components/organisms/navigation/homeowner-navigation.ts) start with Home and Projects. The installer list also includes My quotes. The sidebar toggle saves the expanded or compact state in `sessionStorage` for the current tab. A reload preserves that choice. Without a valid saved choice, the sidebar starts compact (a 3rem icon rail) on screens up to 40rem wide and expanded on wider screens.
Use `--sm-sidebar-width` to change the expanded width (13rem by default). Add links to named Vue routes as pages become available.
Keep future shadcn-vue adaptations inside SolarMatch components. The scaffold does not require Tailwind.

Theme and role are independent root attributes. The service reads only `solarmatch.theme` from local storage. Without a valid saved choice, it uses System. System mode follows the browser; an explicit choice persists across reloads.
The default role is neutral. `data-role="homeowner"` selects green; `data-role="installer"` selects blue. A role accent never grants access.
Use motion only for a pending spinner. Respect reduced motion. Keep each collection's loading, empty, and error states together.

Mount [`LoadingSpinner`](../src/components/atoms/LoadingSpinner.atom.vue) with `<LoadingSpinner v-if="isLoading" />`. The atom displays a circular spinner and the localized status “Loading” 200 ms after mount. To change the delay, pass the numeric `deferMs` prop. Use `:defer-ms="0"` for immediate display. If the parent removes the atom before the delay ends, the atom cancels the timer. With reduced motion, the ring stays still.

Validate forms on submit. Display identified errors below the corresponding field. Preserve the draft after a failed request.

The interface glyphs come from [IBM Carbon Icons](https://github.com/carbon-design-system/carbon/tree/main/packages/icons) (Apache-2.0).

### Dialog components

[`BaseDialog`](../src/components/molecules/BaseDialog.molecule.vue) adapts the shadcn-vue Dialog with Reka UI. Supply a localized `title`, `description`, and a single `BaseButton` in the `trigger` slot. Put the form in the default slot. To submit it from the `action` slot, pass the form ID and `type="submit"` to the button. Close the dialog through `v-model:open` after successful submission. Cancel, Escape, or an outside click dismisses the dialog.

[`ConfirmDialog`](../src/components/molecules/ConfirmDialog.molecule.vue) adapts the shadcn-vue Alert Dialog. Provide the same title, description, and trigger, plus a localized `confirmLabel`. Handle the `confirm` event to apply the action. Cancel receives focus first. Cancel and Escape dismiss without confirmation; an outside click does not dismiss. Both components keep focus inside the open dialog and return focus to its trigger.

The form dialog expands to 40rem. The confirmation dialog expands to 34rem. Both retain side margins on narrow screens. A shaded footer groups the outlined Cancel button with the solid primary action.

### Collection components

- [`BaseTable`](../src/components/atoms/BaseTable.atom.vue) adapts the [shadcn-vue table](https://www.shadcn-vue.com/docs/components/table) to SolarMatch styles. Supply `label`, `rows`, `columns`, and a stable `rowKey` function. Columns select row fields by key. The `header` and `cell` slots customize their content. The optional `row-actions` slot adds an actions column.
- Put [`SortHeader`](../src/components/molecules/SortHeader.molecule.vue) in the `header` slot for sortable columns. Set `sortDirection` on the active column. Handle `select` in the caller and sort the full collection before pagination. For an API list, request the supported sort from the backend.
- [`PaginationControls`](../src/components/molecules/PaginationControls.molecule.vue) takes `page` and `nextPage` and emits `change` with the requested page number. Pass the API's `next_page` directly. A `null` value indicates the last page.
  Place the controls in the table’s optional `footer` slot. The footer centers the pagination controls inside the table frame. A border separates the footer from the scrollable body.
- [`CollectionState`](../src/components/molecules/CollectionState.molecule.vue) shows the default slot when ready. It also supports an initial wait, an `empty` slot, an `error` slot, and a `retry` event. The caller owns the data and requests.

For a table, provide the `body-state` slot only during the initial wait, an error, or an empty result. Put `CollectionState` in that slot for an icon and a visible title. Use the `empty` and `error` slots for additional detail. The full-width state cell centers the visible content below the header. The outer border and viewport height stay fixed, even on a short page. Long lists scroll inside the frame with the column headers fixed at the top. Set `--height-base-table-local` on the component to change its height. Keep pagination visible and pass `disabled` while the data is unavailable.
