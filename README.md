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

## Backend tests

Run these commands from the repository root. Neither suite needs `.env` or the local database.

```sh
uv run --locked pytest backend/users/tests/unit
uv run --locked pytest backend/users/tests/integration
```

Only the integration suite requires Docker. Testcontainers starts a disposable PostgreSQL 17 server.

## Backend lint and format checks

Run these commands from the repository root:

```sh
uvx ruff check --no-cache backend
uvx ruff format --check --no-cache backend
```

`uvx` runs Ruff in an isolated environment. Ruff uses `pyproject.toml` to check `backend/`.
