# How to build a feature

## General

Keep `.env` out of Git.

### Choose the owner

1. Identify the actor, operation, required result, and rejection cases.
2. Use the [module map](architecture.md#module-boundaries) to find the owner. Extend an existing feature if it owns the rule.
3. Check the full operation before you choose the owner.

### Code conventions

- Give each file one responsibility. Keep types together when they define one concept, such as `Actor` and `Role`.
- Use the type that describes the value. Let the compiler infer it when inference preserves that type. Never use type casts or type assertions.
- Validate external data at its entry point. Use the validated result with its domain type.
- In the frontend, validate inbound data with Zod Mini (`zod/mini`). Derive its TypeScript type with `z.infer<typeof schema>`. Use plain TypeScript types for outbound requests and internal application data. See the [API response example](../frontend/README.md#api-requests).
- Use `UPPER_SNAKE_CASE` for named string constants, for example `STORAGE_KEY`.
- Use the owner's enum or constant in comparisons, defaults, DTOs, and responses. Keep exact wire values in contract tests.

### Test conventions

1. Select cases from the contract and acceptance criteria. Name the owner and observable result for each case.
2. Test a shared rule at its owner.
3. Obtain separate approval before you create, edit, or remove tests, fixtures, or snapshots. You can run existing tests without that approval.
4. Mark each phase with `Arrange`, `Act`, and `Assert`. Combine `Act` and `Assert` when an assertion must wrap the operation.

### Check and document the change

1. Before you report any feature complete, update the README beside the code that owns its contract. Verify the final behavior and links.
2. If a page moves or a module gains a page, update [`docs_index.yaml`](../docs_index.yaml).
3. If a change affects module boundaries or system rules, obtain an architecture review. Record approved decisions in [the architecture document](architecture.md).

## Frontend

- For local setup and checks, follow [Run and check](../frontend/README.md#run-and-check).
- In TypeScript, never use explicit or implicit `any` or `unknown`. Type assertions include `value as T` and `<T>value`.
- For repeated frontend input, apply the [debounce rule](../frontend/README.md#when-to-debounce-input).
- For Vue components, follow the [prop name conventions](../frontend/README.md#component-props).
- Before you pass state through a component, check the [shared state and props rule](../frontend/README.md#shared-state-and-props).
- Show one localized success toast only after an asynchronous change that the user requested succeeds. Follow the [toast notification rules](../frontend/README.md#toast-notifications).

## Backend

### Prepare the project

1. Follow [Run locally](../README.md#run-locally) from the repository root. Use the Python version and dependencies in [`pyproject.toml`](../pyproject.toml) and [`uv.lock`](../uv.lock).
2. Keep the same `DJANGO_SECRET_KEY` for all local Django processes.
3. Use `uv run --locked --env-file .env python backend/manage.py` for local management commands. Compose reads `.env` directly. Django needs the variables in its process environment.

`POSTGRES_DB`, `POSTGRES_USER`, and `POSTGRES_PASSWORD` are mandatory. For an absent or empty value, database configuration writes one error to standard error and exits with status `1`.
The default host and port are `127.0.0.1:5432`. Use `POSTGRES_HOST` and `POSTGRES_PORT` to select another database.

### Django app ownership

Keep feature files in the responsible Django app. Quote submission only creates a quote. Acceptance changes projects and quotes, so `actions` owns it.
For a new app, register it in [settings](../backend/config/settings.py) and mount its routes in [config](../backend/config/urls.py).

`backend/utils` supplies shared UTC time and pagination. `backend/test_infrastructure` supplies PostgreSQL fixtures and concurrency helpers. Keep product rules in the feature.

### Source layout

Use [projects](../backend/marketplace/projects/) as a layout example. Create only the files the operation needs.

| Location | Rule |
| --- | --- |
| App `urls.py` | Declare routes only. Use `ApiRoutes` for product views. Keep the health handler in infrastructure and its route in config. |
| `<feature>_view.py` | Use one operation and one method per view. Use a single-method guard. Keep CSRF active. Document the reason for any exemption. |
| `dto/` | Parse request types and formats. Define response fields explicitly. Never trust a client-supplied identity. |
| `validators/` | Check business rules here, even if they need no database query. For a unique key, use an exact lookup. |
| `<feature>_service.py` | Apply ownership, state, and transaction rules. Put imports, constants, and the logger first. Put public operations before private helpers. |
| `<entity>_filters.py` | Define query criteria. Apply access rules and filters before pagination. Use a stable sort with a unique tie-breaker. |
| `models/` | Define one domain entity per file. Put durable constraints in PostgreSQL. Keep model discovery and migrations at the app level. |
| `exceptions/` | Define specific feature failures here. Translate only recognized failures. Let unexpected errors reach the existing handler. |

Add an empty `__init__.py` only when Django needs it for migration discovery. Keep the existing [users model exports](../backend/users/models/__init__.py).

### Python and database conventions

- Never use `typing.cast` or Python `Any`.
- Keep original values in historical migrations.
- Use `HTTPStatus` for Python status codes in both application code and tests.
- Reuse the [page contract](../backend/infrastructure/README.md#pages) for database lists. Limit the query before you materialize rows. A page past the end needs no count query.
- Check explicit input limits at their owner. Do not copy a database limit into a DTO to predict an exception.
- Use `Clock.now()` from `utils.clock` for application timestamps. Use timezone-aware UTC. `BaseEntity` supplies a database default for `created_at`. Use `Clock.now()` for `Project.updated_at`.
- For writes that share state, document the transaction, lock order, and revision check. Preserve the [acceptance lock order](../backend/marketplace/actions/README.md#transaction).
- Log each important success at `INFO` after commit. Record consequential rejections with a stable reason. Use `WARNING` for anomalies and `ERROR` for unexpected failures.
- Include the event, outcome, internal IDs, and request ID when available. Exclude passwords, tokens, street addresses, and raw request bodies.

### Backend tests

- Put tests under `backend/<app>/tests/<feature>/`. Use `unit/` for isolated rules, `integration/` for database behavior, or `e2e/` for live HTTP.
- For project visibility, use an authenticated actor and check the returned projects.
- Share fixtures in the nearest common `conftest.py`. Reuse the PostgreSQL registration in [`backend/conftest.py`](../backend/conftest.py).
- For lock contention, use [the two-connection helper](../backend/test_infrastructure/postgres_concurrency.py). Keep both operations and expected outcomes in the feature test.

Run the relevant suites from the repository root. For one feature, use `uv run --locked pytest backend/marketplace/tests/actions`.
Tests use the environment in `pyproject.toml`. Integration and live HTTP tests require Docker. Testcontainers starts PostgreSQL 17 without the local database or `.env`.

```sh
uv run --locked pytest backend/*/tests/*/unit
uv run --locked pytest backend/*/tests/*/integration
uv run --locked pytest backend/*/tests/*/e2e
```

### Ruff checks

After the last backend Python or Ruff configuration edit, run both checks. Run the second check even if the first fails.

```sh
uvx ruff check --no-fix --no-fix-only --no-cache backend
uvx ruff format --check --no-cache backend
```
