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
| R3 | An installer can submit alternatives and can edit or withdraw only a pending quote. A closed project accepts no new quotes. |
| R4 | Quote acceptance closes the project and declines all other pending quotes. Concurrent actions must not produce two winners or leave the project in an inconsistent state. |
| R5 | The backend calculates price per watt as `total price / (system size in kW × 1,000)` and rounds it to two decimal places. Use exact money values. Reject invalid values such as zero system size or negative prices. |
| R6 | Use PostgreSQL or local DynamoDB. Enforce constraints at the database layer where possible. Validate the backend invariants with pytest against a real database. |
| R7 | Use a Vue 3 single-page app with Vite, Vue Router, and the Composition API. `docker compose up` must start the frontend, backend, and database. |

## Frozen design decisions

- **Module boundaries.** Use a modular monolith. `accounts` owns registration, login, sessions, and profile links. `marketplace` owns projects, quotes, and actions that change both. Homeowner and installer routes call the same marketplace operations. Quote submission belongs to `quotes` because it only creates a quote.
- **Accounts and profiles.** Each account in `public.users` references exactly one homeowner or installer profile. PostgreSQL enforces this with `CHECK (num_nonnulls(homeowner_id, installer_id) = 1)` and a `UNIQUE` constraint on each profile reference. Create the account and profile in one transaction. Do not add a role column or table. Projects reference homeowner profiles. Quotes reference installer profiles.
- **Sessions and route guards.** The session identifies the account. Protected routes return `401` for an absent or invalid session. The `/homeowner/*` and `/installer/*` guards return `403` if the required profile is absent. Controllers take the actor ID from the guard, not from the path or request body.
- **Record and field access.** Marketplace operations enforce ownership and state in database queries. Quote edits and withdrawals match the quote ID, installer ID, and `pending` status in one update. Only the project owner can compare quotes. Only the installer with the accepted quote can read the street address. Controllers do not repeat these checks.
- **Project addresses.** Store ZIP codes as text. Use a composite foreign key from `projects` to `zip_states(zip_code, state)`. Keep a dated GeoNames snapshot in the repository and load it before demo projects. Credit GeoNames and link to CC BY 4.0 in the README. Require a nonblank street address, but do not check deliverability. A missing ZIP/state pair means the snapshot does not support it.
- **Quote acceptance.** `marketplace/actions/accept_quote.py` owns one transaction. Lock the verified homeowner's project with `SELECT ... FOR UPDATE`, then check that it is open. Accept only a pending quote on that project. Decline every other pending quote, including offers from the same installer, then close the project. Leave withdrawn quotes unchanged. Roll back if a check or write fails.
- **Concurrent submissions.** Quote submission locks the same project row before it checks that the project is open and inserts the quote. If submission finishes first, acceptance can decline the new quote. If acceptance closes the project first, submission fails.

## Source package convention

- Organize source packages by business area, then by feature. Keep small features flat. Add technical subpackages within a feature only if they make code easier to find or help enforce dependency rules.
- Keep feature-specific logic in its feature package. Put business rules that multiple features share in the domain package of their business area.
- This convention does not change the frozen module boundaries, the specified quote acceptance path, or rules R1–R7. It does not require a source migration.

## Implementation status

The repository has a Python 3.12+ and Django 5.2 scaffold. The settings do not configure a database, and `urlpatterns` is empty.

| Area | Status | Review when implemented |
| --- | --- | --- |
| Module boundaries, accounts, and access (R1) | Not implemented | Check the module dependencies, profile constraints, session guards, and record ownership. |
| Project addresses and privacy (R2) | Not implemented | Check ZIP/state validation, the GeoNames seed and credit, and street address access before and after acceptance. |
| Quote lifecycle and price per watt (R3, R5) | Not implemented | Check alternative offers, pending-only edits and withdrawals, closed-project submission, exact values, and rounding. |
| Quote acceptance and concurrent submission (R4) | Not implemented | Check the shared project lock and transaction rollback. Test concurrent requests against PostgreSQL. |
| Database and tests (R6) | Not implemented | Check the database configuration, migrations, constraints, and pytest coverage against a real database. |
| Frontend and Compose (R7) | Not implemented | Check the Vue app and verify that `docker compose up` starts all three services. |

## Verification to add during implementation

- Check that controllers call public marketplace operations. They must not import persistence code, database clients, or controllers for the other role.
- Check that `marketplace` does not import controllers or session code. Verify the effective guard on each protected route, including guards from route groups.
- Test `401` and `403`, project and quote ownership, quote state, and street address privacy through the API.
- Use PostgreSQL tests to verify profile constraints and ZIP/state pairs. Test that validation rejects a null, empty, or whitespace-only street address.
- Use two PostgreSQL connections to test concurrent acceptance and concurrent submission versus acceptance. Verify one winner and no pending quotes after closure.

## Maintenance

Use `architecture-guardian` to review architecture-sensitive proposals and changes. Update the implementation status only after you inspect the relevant code and record what the checks confirm. Record only user-approved decisions in this document, with the rationale and affected rule IDs. Keep the assignment brief unchanged.
