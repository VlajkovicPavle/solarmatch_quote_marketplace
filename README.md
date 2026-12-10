# SolarMatch

The backend uses Django 6.1 with PostgreSQL 17.

## Local PostgreSQL database

The current Docker Compose file starts only PostgreSQL 17 for local development.
It does not start Django or Vue.

1. From the repository root, copy `.env.example` to `.env`.
2. Set `POSTGRES_PASSWORD` in `.env` to a password for local development.
   Keep `.env` out of Git.
3. Generate a secret with `python -c "import secrets; print(secrets.token_urlsafe(64))"`.
4. Set `DJANGO_SECRET_KEY` in `.env` to that value. Keep the same key across restarts.
5. Start the database with `docker compose up -d postgres`.

Connect to `127.0.0.1:5432` with the database name, user, and password from
`.env`. Compose requires a value for each of `POSTGRES_DB`, `POSTGRES_USER`,
and `POSTGRES_PASSWORD`.

### Django database configuration

Docker Compose reads `.env`. Django does not read `.env`.
Export `POSTGRES_DB`, `POSTGRES_USER`, and `POSTGRES_PASSWORD` in the host shell
before you start Django or run a Django management command.
If any of these variables is absent or empty, Django reports one structured
error to standard error and exits with status 1.

Set `POSTGRES_HOST` and `POSTGRES_PORT` to override the defaults.
If absent or empty, they default to `127.0.0.1` and `5432`, respectively.
Django uses only PostgreSQL. It does not connect to PostgreSQL when it loads
the settings.

Export `DJANGO_SECRET_KEY` in the host shell for Django. All Django processes
must use the same secret. Run `uv run python backend/manage.py migrate` to create
the account, authentication, content type, and session tables.

### Project ZIP and state data

Projects reference a state code from the state table. The homeowner enters a five-digit ZIP code.
SolarMatch preserves leading zeros and does not check whether the ZIP belongs to the selected state.

The initial marketplace migration creates the project and state tables and loads the state codes and names.

## Code conventions

In each service module, keep imports, module constants, and the logger at the top. Define all public types and operations before the first private helper.

Use the owning enum member or named constant wherever application code needs its value. For example, use `Role.HOMEOWNER` in a response and `Literal[Role.HOMEOWNER]` in its type declaration. If several callers need the same domain value, define it once in the component that owns it.

Keep literal field names where a framework requires them. Keep exact wire values in tests that verify the external API contract. Historical migrations must retain the values they originally applied.

## Backend tests

Run these commands from the repository root. None of the suites needs `.env` or the local database.

```sh
uv run --locked pytest backend/*/tests/*/unit
uv run --locked pytest backend/*/tests/*/integration
uv run --locked pytest backend/*/tests/*/e2e
```

The integration and end-to-end suites require Docker. Testcontainers starts a disposable PostgreSQL 17 server. The end-to-end suite sends real HTTP requests to a live Django server.

To run one feature, pass its test directory: `uv run --locked pytest backend/marketplace/tests/projects`.

### Test conventions

- Put each backend test under `backend/<module>/tests/<feature>/` in `unit/`, `integration/`, or `e2e/`. Choose the feature that owns the behavior. Create a directory only when that feature has tests of that type.
- Put shared fixtures in the nearest `conftest.py` that covers their consumers. Keep the PostgreSQL fixture registration in `backend/conftest.py` so all integration tests use the same database.
- For a test where one database write must wait for another, use `backend/test_infrastructure/postgres_concurrency.py`. Keep the two operations and their expected outcomes in the feature test.
- Choose test cases from the specified flows and acceptance criteria. Do not read implementation source code to assemble cases. Assert the observable result that the contract requires.
- Test each rule where the project defines it. Use shared infrastructure as a prerequisite unless its behavior is the subject of the flow. For example, sign in to check project visibility; check session rejection in the authentication suite.
- Mark each test phase with a comment: `Arrange` for prerequisites, `Act` for the operation, and `Assert` for the expected result.
- If an assertion must wrap the operation, use `Act` and `Assert` in one comment. For example, `pytest.raises` checks the exception as the operation runs.
- Reuse fixtures, helpers, and test data when tests need the same setup or operation. Keep the behavior under test and its expected result visible in each test.

## Backend lint and format checks

Run these commands from the repository root:

```sh
uvx ruff check --no-cache backend
uvx ruff format --check --no-cache backend
```

`uvx` runs Ruff in an isolated environment. Ruff uses `pyproject.toml` to check `backend/`.
