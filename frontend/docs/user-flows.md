# User flows

The Vue 3 client requires a session for `/` and `/projects`. Homeowners see their own projects. Installers browse open projects. Signed-out visitors go to `/sign-in`, which provides the login and registration forms. In the shell header, a vertical divider separates the brand from the signed-in visitor’s full name in semibold text. A centered dot separates the name from the role label. A house icon follows **Homeowner**, and a hard hat icon follows **Installer**. The **Log out** button sits beside the theme selector on the right. The header wraps on narrow screens.

## Sign-in and registration

The [sign-in page](../src/components/pages/auth/SignIn.page.vue) centers one visible form and shows login by default at `/sign-in`. **Create an account** opens `/sign-in#register`. **Log in** and successful registration open `/sign-in#login`. Both links preserve the form drafts. Short screens can scroll to the end of the form.

Both forms share a decorative [solar array](../src/assets/solar-array.svg) at the lower right. The illustration uses the neutral line color in each theme. On narrow screens, it sits below the form.

The [login form](../src/components/organisms/auth/LoginForm.organism.vue) calls the login service, which clears the cached account after success. The form then opens the home page without a success toast.

The [registration form](../src/components/organisms/auth/RegisterForm.organism.vue) calls the [user service](../src/auth/user.service.ts) with a [typed request](../src/auth/dto/register-request.dto.ts). Only an installer can supply an optional company name. The form sends the exact password. After a `201`, it clears the password and shows one success toast. The page returns to the login form. Registration does not start a session. A failed request keeps the registration form open and preserves the draft.

Select **Log out** to end the session and return to `/sign-in`. If logout fails, the shell keeps the account and offers another attempt.

## Home

Below the shared Home title, **From rooftop to quote**, the [marketplace guide](../src/components/organisms/home/MarketplaceGuide.organism.vue) spans the full content width. The tinted blueprint grid centers the solar array in a shallow 4:1 frame and preserves its proportions. Three numbered steps follow: **Post a project**, **Receive quotes**, and **Compare offers**. On narrow screens, the steps form a single column.

## Projects

The [Projects page](../src/components/pages/projects/Projects.page.vue) reads the account ID from the shared account query without another `GET /me/v1` request. Without an account, it sends no projects request. The `page` query parameter defaults to 1. Each page contains up to ten projects and stays fresh for one minute. If a request fails, the table shows the last available rows with a notice. If no rows are available, the table shows an error and offers **Retry**.

The Projects page uses the shared solar array illustration beside its title. The table fills the space below the heading within the shell's content gutter. Long lists scroll inside the table. The pagination controls stay at the bottom. On narrow screens, the table scrolls horizontally.

Select a project row to open the [Project Details page](../src/components/pages/projects/ProjectDetails.page.vue) at `/projects/:projectId/details`. With a keyboard, press Tab to focus a row, then press Enter. The route preserves the source page and state filter. The page selects the row from the account's list cache and passes it to the detail component for that role. On a cache miss, it requests the source project list page. A visible project loads its quote table separately. **Back to projects** restores the page and state filter. If the project is absent, the back button remains available.

Installers can select or clear a state on **Open projects**. Either change returns to page 1. The [installer detail component](../src/components/organisms/projects/InstallerProjectDetail.organism.vue) shows read-only rows for the project ID, revision, ZIP code, state, roof type, and average monthly electric bill. The installer response excludes the street address and homeowner note. See the [backend visibility contract](../../backend/marketplace/projects/README.md#read-projects).

### Create a project

For homeowners, **Create project** opens a [draft dialog](../src/components/organisms/projects/CreateProjectDialog.organism.vue). It collects the street address, ZIP code, state, average monthly electric bill, roof type, and optional note.

The [state autoselect](../src/components/atoms/BaseAutoselect.atom.vue) requests the first [state catalog](../../backend/marketplace/locations/README.md) page only when the field opens. The popup opens below the state field and matches its width. Search matches part of a name or code across the full catalog after a short pause. **Next** and **Previous** request individual pages. The selected name and code stay in the draft when the search or page changes.

The roof selector uses the values and labels from [`GET /api/projects/v1/roof-types`](../../backend/marketplace/projects/README.md#read-projects). Both fields offer **Retry** after a request failure. Vue Query reuses successful catalog results across dialog visits. Each state page and search has a separate cache entry. Inactive entries expire after the default five minutes.

Registration and the [project draft form](../src/projects/form/use-project-draft-form.ts) use the same [field validators](../src/utils/field-validators.ts) for the nonblank rule. The project form also uses these validators for ZIP codes, decimal bill amounts, and note length in Unicode code points. The form owns the note limit and localized error messages. It accepts state and roof type selections directly from the backend catalogs.

The draft preserves the ZIP code and bill as text, including leading and trailing zeros. When a text field loses focus, it shows any error below the control. Corrections update the feedback immediately. The bill must be nonnegative and represent whole cents. The note limit is 1,000 characters.

**Create project** checks the draft and identifies missing selections. A valid draft sends one CSRF-protected [`POST /api/homeowner/v1/projects`](../../backend/marketplace/projects/README.md#create-edit-or-delete). The session identifies the owner. While the request is pending, the dialog blocks repeat submissions and dismissal. A request failure preserves the draft unless the session expires.

After success, the dialog closes and shows one success toast. The client refreshes the homeowner’s current list page and marks the other cached pages for that account stale. Projects appear in ascending ID order, so the new project can appear on a later page.

### Edit or delete a project

For homeowners, **Edit** and **Delete** appear beside the title of an open project. Closed projects are read-only. **Edit** activates the [field editors](../src/components/molecules/projects/ProjectFieldEditor.molecule.vue) in the same detail rows. The project ID, revision, and status remain read-only. **Cancel** restores the displayed values. **Save** sends all editable fields and the selected revision in the PUT body. **Delete** requires confirmation and sends the selected revision in the DELETE query without a body. See the [project write contract](../../backend/marketplace/projects/README.md#create-edit-or-delete).

A list refresh does not replace the revision in the [homeowner detail component](../src/components/organisms/projects/HomeownerProjectDetail.organism.vue). A pending write blocks repeat submissions. Failed edits keep the draft. After a conflict, return to the list and select the project row again to review its current values. A successful edit or deletion shows one success toast and returns to the source list page. The list refreshes for that homeowner account.

## Quotes

**Project details** shows a paginated [quote table](../src/components/organisms/quotes/QuoteTable.organism.vue) below the project fields. The table occupies at least `20rem` and fills any extra height above the bottom gutter. If the fields and table need more space, the page scrolls. Both roles see only offers that installers did not withdraw. Homeowners see offers from all installers for their own project. Installers see only their own offers. In this table and **My quotes**, select a quote row to open the [quote detail page](../src/components/pages/quotes/QuoteDetails.page.vue). Tab and Enter work as on the Projects page. The route preserves the source pages, filters, and sort order. The table and detail page show the backend's price per watt.

On the quote detail page, the homeowner sees **Accept** for a pending quote with a revision on their matching open project. A direct visit uses the homeowner’s source quote and project list pages to check eligibility. Stale data, an incomplete refresh, or a failed source query prevents confirmation. Use **Retry** to refresh stale data. A different route or account does not retain an open confirmation dialog.

The [confirmation dialog](../src/components/organisms/quotes/AcceptQuoteDialog.organism.vue) keeps the quote ID, total price, and revision from the moment it opens. **Cancel** sends no request. **Accept** sends one [acceptance request](../../backend/marketplace/actions/README.md#request) with only the reviewed revision. The client does not retry the request.

A `204` shows one success toast and makes the project detail read-only. Acceptance closes the project and declines all its other pending quotes. A `409` uses the shared error toast. Both responses mark the homeowner’s project pages and that project’s quote comparisons stale and refresh the active queries. The current page and sort do not change. After a conflict, review the refreshed quote and open a new confirmation dialog before another attempt. If the refresh fails, use **Retry**.

Installers can also open **My quotes** from the sidebar. This list includes their offers across projects, including closed projects. A project filter alone does not hide withdrawn quotes. Only an accepted quote detail requests the street address through the [installer address endpoint](../../backend/marketplace/quotes/README.md#installer-routes).

From either table, an installer sees **Edit** and **Withdraw** beside the title of their pending quote. **Edit** opens the offer fields in place. **Cancel** discards the draft. **Save** replaces the offer terms; the backend recalculates the price per watt. **Withdraw** requires confirmation and changes the status to `withdrawn`. The quote disappears from **Project details** but stays in **My quotes** unless a status filter excludes it. Both operations return to the source table after success. Homeowners and installers with nonpending quotes see read-only details.

On an open project, **Create quote** opens the [quote dialog](../src/components/organisms/quotes/CreateQuoteDialog.organism.vue). The form submits the offer terms and the project revision the installer reviewed. A successful request closes the dialog, shows one toast, and refreshes the installer's quote list. The installer can submit another offer on the same project. See the [offer contract](../../backend/marketplace/quotes/README.md#offer-terms).
