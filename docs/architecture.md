# SolarMatch architecture

SolarMatch is a modular monolith. One Django process serves the API. Two Django apps, `users` and `marketplace`, share one PostgreSQL database.

## Module boundaries

| Owner | Responsibility |
| --- | --- |
| [`config`](../backend/config/) | Database settings, installed apps, middleware order, and root URLs. |
| [Infrastructure](../backend/infrastructure/README.md) | Health, route guards, HTTP exceptions, and shared request and model types. |
| [Users](../backend/users/README.md) | Accounts, profiles, credentials, sessions, and actor identity. |
| [Locations](../backend/marketplace/locations/README.md) | Supported state codes and names. |
| [Projects](../backend/marketplace/projects/README.md) | Homeowner project writes and role-specific project reads. |
| [Quotes](../backend/marketplace/quotes/README.md) | Installer offers, price per watt, homeowner comparison, and address access. |
| [Actions](../backend/marketplace/actions/README.md) | Quote acceptance. One transaction changes both the project and its quotes. |
| [Vue client](../frontend/README.md) | Browser routes, component state, theme, and user feedback. |

Product code follows the Django app, then the feature. Routes, migrations, and model discovery belong to the app. See the [source layout](../backend/docs/how-to-build-a-feature.md#source-layout).

Each frontend feature owns its API paths in `frontend/src/<feature>/<feature>-api-routes.ts`. The [shared API catalog](../frontend/src/api/api-routes.ts) combines the feature catalogs for all callers.

Each frontend feature with pages declares its page routes in `frontend/src/<feature>/<feature>-routes.ts`. The [main router](../frontend/src/router/router.ts) combines shell and standalone routes and owns the catch-all redirect.

Both account roles can enter `/`. The Vue router checks the shared account cache before it opens a protected page. On a cache miss, it waits for Django's account response. An anonymous result sends the visitor to `/sign-in`. A request failure shows a retry control without protected content. `/sign-in` is public and needs no account request.

The client retains the account result in memory until a reload or session change. A protected API `401` ends cached access. Django owns session identity, access rules, and product calculations. The Vite development server forwards the configured browser API prefix (normally `/api`) to Django's `/api` routes.

## Request and data flow

1. Django restores the account from the session. The session guard and CSRF middleware check the request.
2. The actor resolver supplies the role and profile ID. The route checks the required role.
3. The view checks the HTTP method and request format. It passes the session identity and validated input to the service.
4. The service applies access rules in the database query. PostgreSQL enforces references and constraints. The view returns the permitted fields.

## System rules

| ID | Contract and implementation |
| --- | --- |
| R1 | One account references exactly one homeowner or installer profile. Queries use the session profile ID. Homeowners control their own projects. Installers control their own quotes. |
| R2 | Installer lists and open project details omit the street address. Only the installer with the accepted quote can read the closed project and its address. Django enforces this rule in project detail and quote address requests. Installer responses always omit the homeowner note. |
| R3 | Installers can submit alternatives on open projects. Only the owner of a pending quote can edit or withdraw it. These operations do not lock the project. |
| R4 | Submission and acceptance both lock the project first. Acceptance also locks the selected quote and checks its revision. One commit accepts one quote, declines other pending quotes, and closes the project. |
| R5 | The backend uses exact decimal terms. It divides price by system size in watts and rounds half up to the cent. |
| R6 | PostgreSQL 17 enforces constraints, including at most one accepted quote per project. Integration tests use a disposable PostgreSQL database. |
| R7 | [Docker Compose](../docker-compose.yml) starts PostgreSQL, Django, and Vite. Django migrates before it serves requests. PostgreSQL uses a Docker-managed named volume. A separate [demo command](../backend/marketplace/management/commands/seed_demo.py) calls the product services in one transaction. |

Project revisions protect the project an installer reviewed. Quote revisions protect the offer a homeowner reviewed. A status change alone does not change either revision.
See the [acceptance tests](../backend/marketplace/tests/actions/) for concurrent submission, competing acceptances, rollback, and address access over HTTP.
