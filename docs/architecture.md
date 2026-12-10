# SolarMatch Architecture

**Status: Architecture baseline.** The requirements and frozen design describe the target. See [Implementation status](#implementation-status) for what the repository contains. Revise the design only at the user's explicit request.

## Sources

- [Assignment brief](quote-marketplace-brief.md): source of product requirements and technical constraints.
- [`pyproject.toml`](../pyproject.toml), [`settings.py`](../backend/config/settings.py), and [`urls.py`](../backend/config/urls.py): evidence for the current backend scaffold.

## Required invariants

| ID | Rule |
| --- | --- |
| R1 | The backend enforces ownership even when a client bypasses the user interface. Homeowners see only their projects and the quotes on them. Installers see only their own quotes. |
| R2 | An installer can see a project's ZIP code and state, but cannot see its street address until the homeowner accepts that installer's quote. |
| R3 | An installer can edit or withdraw only an owned pending quote. An installer can submit alternatives on an open project. A closed project accepts no new quotes. |
| R4 | Quote acceptance closes the project and declines all other pending quotes. Concurrent actions must not produce two winners or leave the project in an inconsistent state. |
| R5 | The backend calculates price per watt as `total price / (system size in kW × 1,000)` and rounds it to two decimal places. Use exact money values. Reject invalid values such as zero system size or negative prices. |
| R6 | Use PostgreSQL or local DynamoDB. Enforce constraints at the database layer where possible. Validate the backend invariants with pytest against a real database. |
| R7 | Use a Vue 3 single-page app with Vite, Vue Router, and the Composition API. `docker compose up` must start the frontend, backend, and database. |

## Frozen design decisions

- **Module boundaries.** Use a modular monolith. `users` owns registration, login, sessions, profile links, and the user and profile schema. `marketplace` owns projects, quotes, and actions that change both. Homeowner and installer routes call the same marketplace operations. Quote submission belongs to `quotes` because it only creates a quote.
- **Users and profiles (R1, R6).** Use `users`, `homeowner_users`, and `installer_users` in application code and PostgreSQL so each entity has the same name across both layers. Keep both profile tables in the default `public` schema so the initial migration needs no custom schema SQL. Each account in `public.users` references exactly one of these profiles. PostgreSQL enforces this with `CHECK (num_nonnulls(homeowner_id, installer_id) = 1)` and a `UNIQUE` constraint on each profile reference. Create the account and profile in one transaction. Do not add a role column or table. Projects reference `public.homeowner_users`. Quotes reference `public.installer_users`.
- **Sessions and route guards.** The session identifies the account. Protected routes return `401` for an absent or invalid session. The `/homeowner/*` and `/installer/*` guards return `403` if the required profile is absent. Controllers take the actor ID from the guard, not from the path or request body.
- **Pending offer edits (R3).** An installer replaces the offer terms without an expected quote revision. The same update increments the quote revision once if any offer term changes. If two edits succeed while the quote is pending, the later write determines the saved terms. Neither edit can change the installer, project, or status.
- **Record and field access.** Marketplace operations enforce ownership and state in database queries. Quote edit and withdrawal each match the quote ID, installer profile ID, and `pending` status in one update. Neither operation locks or changes the project. Only the project owner can compare quotes. Only the installer with the accepted quote can read the street address. Controllers do not repeat these checks.
- **Project addresses (R2, R6).** The homeowner selects a state and types a ZIP code. Each project references a supported code in `states`, which stores the two-letter code and display name. Store the ZIP as text and require exactly five ASCII digits so leading zeros survive. The state list supports installer filters without a postal catalog. Require a nonblank street address. Do not check postal deliverability or whether the ZIP belongs to the state.
- **Quote acceptance.** `marketplace/actions/accept_quote.py` owns one transaction. Lock the verified homeowner's project with `SELECT ... FOR UPDATE`, then check that it is open. Lock the selected quote and check its status and revision. Accept only a pending quote on that project whose revision matches `expected_quote_revision` from the homeowner's comparison item. Decline every other pending quote, including offers from the same installer, then close the project. Leave withdrawn quotes unchanged. Roll back if a check or write fails.
- **Concurrent submissions.** Quote submission locks the same project row before it checks that the project is open and inserts the quote. If submission finishes first, acceptance can decline the new quote. If acceptance closes the project first, submission fails.

## Source package convention

- Organize backend product code by owning Django app, then by feature. Use the `users` layout as the pattern. Put models in `models/`, DTOs in `dto/`, and business validators in `validators/`. Create each directory only when needed.
- Define custom exceptions in the owning feature's `exceptions/` directory. Do not define them in service modules. For example, `marketplace/projects/exceptions/project_write_conflict.py` defines `ProjectWriteConflict`.
- Keep `<feature>_view.py`, `<feature>_service.py`, and `<entity>_filters.py` at the feature root when those responsibilities exist. Keep route declarations, migrations, and Django model discovery at the app level.
- `backend/marketplace/locations/` owns the state list and exact state lookup. Define `State` in `models/states_models.py` within that feature. Import it in `backend/marketplace/models.py` for Django model discovery.
- Define `Project` in `backend/marketplace/projects/models/project.py`. Keep `ProjectStatus` and `RoofType` beside it in `enums.py`. Import `Project` in `backend/marketplace/models.py` for Django model discovery.
- Keep feature-specific logic in its feature package. Put business rules that multiple features share in the domain package of their business area.
- This convention does not change the frozen module boundaries, the specified quote acceptance path, or rules R1–R7. It does not require a source migration.

### Module routes

Each product module declares its routes in `urls.py` with `ApiRoutes` from `infrastructure.api_routes`. The root URL configuration mounts each module under `/api/`. Select an access group, then call `.path(route, view, name=...)` for each synchronous view. Each call returns one named Django URL pattern.

| Group | Path beneath `/api/` | Access |
| --- | --- | --- |
| `ApiRoutes.public().versioned("1")` | `public/v1/<route>` | No session required. CSRF checks still apply. |
| `ApiRoutes.authenticated().versioned("1")` | `v1/<route>` | A valid session is required. |
| `ApiRoutes.for_role(role).versioned("1")` | `<role>/v1/<route>` | A valid session and the specified `Role` are required. |

Pass the version as a string of ASCII digits, such as `"1"` or `"12"`. `.versioned("1")` returns a new group. Other declarations can reuse the original group. Without `.versioned(...)`, the group adds no version segment. The users module uses literal `me/v1` and `logout/v1` paths to preserve the existing URLs.

The role guard checks `request.actor.role` before the view runs. The service still enforces record ownership (R1).

Each view handles one operation and accepts exactly one HTTP method. Use a single-method guard such as `@require_GET` or `@require_POST`. A GET view does not also accept HEAD. CSRF checks also apply to public endpoints, including health.

### State list

`GET /api/locations/v1/states?code=MA&page=1&size=10` returns one page of state codes and names for either signed-in role. Omit `code` to read an unfiltered page. An exact code with no match returns an empty page.

`StateListRequestDTO` inherits pagination from `PagedListRequestDTO` and supplies the optional `ByCode` criterion. The shared DTO converts the request to one `PagedFilter`. The view passes it to `find_states`; it does not parse pagination separately.

Pages start at 1. The default size is 25 and the maximum is 100. `items` contains up to `size` rows ordered by name and code. The response also contains `page`, `size`, and `next_page` (`null` on the last page). An authenticated `HEAD` request returns `405` with `Allow: GET`. Invalid GET parameters return `400`; an absent or invalid session returns `401`.

### Project list

`GET /api/v1/projects` serves both roles. The view passes the session actor and the parsed query to the projects service. The service selects the query and response fields from the actor's role:

| Session role | Projects | Response fields |
| --- | --- | --- |
| `homeowner` | The actor's own projects, open or closed. | `id`, `revision`, `state`, `zip_code`, `roof_type`, `average_monthly_electric_bill`, `status`, `street_address`, `note`. |
| `installer` | Open projects from any owner. Optional `state=MA` restricts the result to one state. | `id`, `revision`, `state`, `zip_code`, `roof_type`, `average_monthly_electric_bill`. |

The installer query never selects the street address or the free-text note. The ZIP and monthly bill are strings. Both queries apply access rules and filters before pagination and order rows by project ID.

Each response contains `type` (`homeowner` or `installer`), `items`, `page`, `size`, and `next_page`. Empty pages retain the session role. The default page size is 25 and the maximum is 100. A missing or invalid session returns `401`. Invalid query parameters return `400`, including client-supplied identity parameters or `state` on a homeowner request.

### Homeowner project operations

`/api/homeowner/v1/projects` requires a homeowner session. The session actor supplies the owner. The service restricts each lookup by both project ID and owner ID. An unknown ID and another owner's ID both return `404`.

| Method | Path under `/api/homeowner/v1` | Success |
| --- | --- | --- |
| POST | `/projects` | `201` with the new open project at revision `1`. |
| PUT | `/projects/{id}/edit` | `200` with the project and its current revision. |
| DELETE | `/projects/{id}/delete?expected_revision=5` | `204` with no body. The operation permanently removes the project. |

POST and PUT return the same fields as a homeowner project list item. Both services apply `ProjectSubmissionValidator`. PUT replaces all editable fields. An omitted or null `note` clears the note. The server assigns `owner`, `status`, and `revision`.

PUT requires `expected_revision` as a positive JSON integer in the body. DELETE requires exactly one positive integer `expected_revision` in the query string and no request body. An invalid or absent revision returns `400`. Use the revision from the project the user reviewed.

Edit and delete lock the owner's project inside a transaction. A revision mismatch, a closed project, or any quote on the project returns `409`. A withdrawn quote also blocks both operations. A conflict makes no change. Fetch the latest project before another attempt.

A change to any editable field advances `revision` once, even if only the private note or street address changes. An identical edit with the current revision preserves both `revision` and `updated_at`. Existing projects start at revision `1` after migration.

### Project roof types

`GET /api/projects/v1/roof-types` returns `roof_types` for either signed-in role. Each item has a `value` for the `roof_type` submission field and a `label` for display.

The projects service reads `RoofType.choices` in declaration order. This endpoint returns the complete fixed enum without pagination or a roof type database query.

### Quote model

- New quotes start at revision `1`. The migration assigns revision `1` to existing quotes. PostgreSQL requires `revision >= 1`. An identical edit or a status change alone preserves the revision.
- Each quote belongs to one project and one installer profile. An installer can offer several alternatives on the same project. At most one quote per project can have status `accepted` (R3, R4).
- A quote starts as `pending`. Withdrawal retains the row with status `withdrawn`. Acceptance is final. The project foreign key uses `ON DELETE CASCADE`. This removes quotes if PostgreSQL deletes their project; it does not grant permission to delete the project (R3, R4).
- A free offer has a `total_price` of zero. Prices must be finite, nonnegative, and exact to the cent. `Quote.price_per_watt` delegates to `marketplace/quotes/price_per_watt.py`, which divides total price by system size in watts and rounds half up to the nearest cent (R5).
- System size in kW and estimated annual production in kWh accept positive, finite decimals. Panel count must be a positive integer. Warranty must be a nonnegative whole number of years; zero means no warranty. Panel manufacturer is required, nonblank text. The message is optional.

### Installer quote submission

`POST /api/installer/v1/projects/{project_id}/quotes` requires an installer session and a CSRF token. The URL supplies the project ID. The session actor supplies the installer profile ID.

Send `expected_project_revision` as a positive JSON integer from the project the installer reviewed. Send `system_size_kw`, `total_price`, and `estimated_annual_production_kwh` as decimal strings. Use JSON integers for `panel_count` and `warranty_years`. Send `panel_manufacturer` as text. If the request omits the text field `message`, the service stores an empty string. The API rejects unknown fields, including identity, `status`, and `price_per_watt`.

The service validates the offer before it locks the project row by ID. Under the same lock as homeowner edits and deletes, it checks the revision and open status, then inserts a pending quote. Submission never changes the project. Existing quotes do not prevent alternative offers.

`QuoteSubmissionValidator` accepts system sizes from 0.001 to 100 kW and total prices from $0.00 to $1,000,000.00, inclusive. These limits apply to every new offer and every replacement of its terms. Existing quotes remain unchanged until an installer edits them. The database constraints do not enforce these submission limits.

Success returns `201` with `id`, `project_id`, all seven offer fields, `status`, and `price_per_watt`. Decimal values are strings. The response includes neither the street address nor the homeowner note. Invalid input returns `400`. A missing project returns `404`. A stale revision or a closed project returns `409`. No rejection creates a quote.

### Installer quote list, detail, address, edit, and withdrawal

These routes require an installer session. Each operation uses the session actor's installer profile ID. All successful GET responses are private and prohibit cache storage.

| Method | Path under `/api/installer/v1` | Success |
| --- | --- | --- |
| GET | `/quotes` | `200` with `items`, `page`, `size`, and `next_page`. |
| GET | `/quotes/{id}` | `200` with the installer's quote. |
| GET | `/quotes/{id}/address` | `200` with only `street_address` for the installer's accepted quote. |
| PUT | `/quotes/{id}/edit` | `200` with the updated quote and its calculated `price_per_watt`. |
| DELETE | `/quotes/{id}/withdraw` | `204` without a body. Only the status changes, from `pending` to `withdrawn`. |

The list restricts rows to the session installer. Use `status` for an exact quote status, `project_id` for one project, or both together. Omit both to include all of the installer's quotes. The service applies both filters before pagination and orders quotes by ascending ID. A valid filter with no match returns an empty page. Pages start at 1; the default size is 25 and the maximum is 100. Duplicate, unknown, or invalid parameters return `400`.

Each list item and detail response has the same fields as the submission response. Neither includes the project's street address or homeowner note, even for an accepted quote.

The address query selects only the project's street address. It matches the quote ID, session installer profile ID, and `accepted` status. A missing, foreign, or nonaccepted quote returns the same `404` response.

Detail, address, edit, and withdrawal accept no query parameters. Edit and withdrawal require a CSRF token. Withdrawal accepts no request body. A missing or foreign quote returns `404`. An edit or withdrawal of an owned nonpending quote returns `409` without a change.

An edit replaces all offer terms. Send the same six required offer fields as for submission. If the request omits `message`, the edit clears the previous message. Invalid terms, unknown fields, and query parameters return `400`. Do not send identity, status, project or quote revision, or `price_per_watt`. The response has the same fields as the submission response.

### Homeowner quote comparison

`GET /api/homeowner/v1/projects/{project_id}/quotes` requires a homeowner session. The service matches both the project ID and the session owner's profile ID. A missing or foreign project returns `404`. An owned project without quotes returns `200` with an empty page.

The list includes all quote statuses. Use `sort=total_price` (default) for lowest price first, `sort=price_per_watt` for lowest displayed price per watt first, or `sort=warranty_years` for longest warranty first. The database sorts before pagination and uses ascending quote ID for ties. The price-per-watt sort compares whole cents after half-up rounding, not the unrounded prices.

Use `page` and `size` with the same limits and page metadata as the installer list. Each comparison item adds the quote's current `revision` to the installer quote fields. Duplicate, unknown, or invalid parameters return `400`. The response is private and prohibits cache storage.

### Homeowner quote acceptance

`POST /api/homeowner/v1/projects/{project_id}/quotes/{quote_id}/accept` accepts the quote the homeowner reviewed. Send `{"expected_quote_revision": 3}` with the revision from that quote's comparison item. `marketplace/actions/actions_view.py` passes the session homeowner's profile ID and the request values to the acceptance service.

| Response | Result |
| --- | --- |
| `204` | The quote is accepted, all other pending quotes on that project are declined, and the project is closed. The response has no body. |
| `400` | The revision is absent or is not a positive JSON integer, the body is invalid, or the request includes extra fields or query parameters. |
| `404` | The project does not exist or belongs to another homeowner. On an open project, the selected quote does not belong to that project or does not exist. |
| `409` | The project is closed, the quote is no longer pending, or its revision has changed. Read the comparison again before another decision. |

Closure updates the project timestamp. Status changes preserve project and quote revisions. A repeat request after success returns `409` without changing the result.

### Project middleware

Place `exception_middleware.py`, `login_required_middleware.py`, and `actor_middleware.py` in `backend/infrastructure/middleware/`. These modules adapt Django request processing; they do not own account rules. The actor middleware calls `users.access.actor_resolver.resolve_actor`. The `users.access` package retains ownership of actor resolution (R1).

Keep chain registration and order in `backend/config/middleware.py`. Use Django middleware directly from Django. This move changes no route, guard behavior, or rule R1–R7.

### Users registration exception

`users` owns registration directly. Use `backend/users/users_service.py` for `create_account`. Do not create a separate registration package. Keep the registration DTOs and their adapter in `backend/users/dto/create_account_dto.py`. Under `backend/users/models/`, use `users_models.py` for `User`, `homeowner_users_models.py` for `HomeownerUser`, and `installer_users_models.py` for `InstallerUser`. This layout separates registration data transfer from Django persistence without a separate registration feature.

Use `backend/users/models/__init__.py` to import and export the three entities. This preserves Django model discovery and the existing `users.models` imports. The approved exception to the package-marker rule applies only to this file. The layout does not change the migrations, the account transaction, or rules R1 and R6.

### Users credential check exception

Use `backend/users/users_service.py` for `verify_credentials`. Keep `LoginDTO` in `backend/users/dto/login_dto.py`. This small, role-independent check reuses the users service and DTO directory without a separate login package. The exception applies only to the source package convention. Rules R1–R7 do not change.

### Users current-account exception

Define `UserSummaryDTO` and its module-level factory `from_user(user)` in `backend/users/dto/user_summary_dto.py`. The factory returns a summary dictionary with `type` as the discriminator for the DTO union. This keeps the conversion with its output type.

Expose the current-account summary only through authenticated `GET /api/me/v1` at the HTTP boundary. The `me` view in `backend/users/users_view.py` returns `from_user(request.user)` as JSON. This gives the client its own account summary without an account ID from the client. The session guard returns `401` for an absent or invalid session.

This layout follows the other small account operations without a separate feature package. The exception applies only to the source package convention. The `users` module retains ownership, and rules R1–R7 do not change.

### Project submission validation

`ProjectSubmissionDTO` checks field types and formats without database access. For example, it requires a two-letter state code and preserves a five-digit ZIP as text.
The monthly bill must be a decimal string, such as `"125.50"`. The DTO rejects JSON numbers and converts the string directly to `Decimal` to preserve precision. PostgreSQL storage limits are not part of the submission contract.
`ProjectSubmissionValidator` in `marketplace/projects/validators/` owns business rules (R5, R6). It checks state membership, the monthly bill, and the note limit.
A business rule belongs in the validator even when it needs no database query. The state selector reads a page ordered by name and code. The validator checks one state by its unique code; it never reads a page to establish membership.

## Implementation status

[`backend/config/urls.py`](../backend/config/urls.py) declares the health route and mounts the module routes at `/api/`. The `users` module owns CSRF, registration, login, logout, and the current account. The `marketplace` module owns the state list, projects, installer quotes, and homeowner quote comparison and acceptance.

| Area | Status | Review when implemented |
| --- | --- | --- |
| Module boundaries, `users`, and access (R1) | PostgreSQL API tests cover session-based project list access and homeowner isolation. | Verify homeowner project creation and rejection of cross-owner edits and deletes against PostgreSQL. |
| Project addresses and privacy (R2) | The installer project list excludes the street address and note. Quote list and detail expose only quote fields. The [live HTTP tests](../backend/marketplace/tests/actions/e2e/) check address access for the winner and the other installer. | Verify the same flow through the product UI when it exists. |
| Quote lifecycle and price per watt (R3, R5) | Submission creates a pending offer. List and detail return the installer's own quotes and the model's price per watt. An installer can replace the terms or withdraw an offer only while the owned quote is pending. | Check edit and withdrawal versus acceptance with two connections. |
| Quote acceptance and concurrent submission (R4) | PostgreSQL 17 tests verify competing acceptances and both orders of acceptance versus submission. A forced failure at project closure rolls back the winner and declines. PostgreSQL also enforces one accepted quote per project. | Repeat these checks if the lock order or transaction changes. |
| Database and tests (R6) | The integration suites use disposable PostgreSQL 17. Two-connection tests verify lock contention and the result after retry for two edits, an edit and a quote in either order, and two alternative quotes at one revision. API tests verify that stale or closed projects reject a quote without an insert. Sequential project tests cover both orders of edit versus delete. Manual checks also covered quote submission versus deletion and closure. | Run the [acceptance tests](../backend/marketplace/tests/actions/) with `uv run --locked pytest backend/marketplace/tests/actions`. |
| Frontend and Compose (R7) | Not implemented | Check the Vue app and verify that `docker compose up` starts all three services. |

## Verification to add during implementation

- Check that controllers call public marketplace operations. They must not import persistence code, database clients, or controllers for the other role.
- Check that `marketplace` does not import controllers or session code. Verify the effective guard on each protected route, including guards from route groups.
- Test `401` and `403`, project and quote ownership, quote state, and street address privacy through the API.
- Use PostgreSQL tests to verify profile constraints, state membership and five-digit ZIP format. Verify that a ZIP can start with zero. Test that validation rejects a null, empty, or whitespace-only street address.

## Maintenance

Use `architecture-guardian` to review architecture-sensitive proposals and changes. Update the implementation status only after you inspect the relevant code and record what the checks confirm. Record only user-approved decisions in this document, with the rationale and affected rule IDs. Keep the assignment brief unchanged.
