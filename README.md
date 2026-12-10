# SolarMatch

## Quick start with Docker Compose

```sh
docker compose up
```

On `main`, Compose starts only PostgreSQL. Follow [Run locally](#run-locally) for the database configuration, migrations, API, and client.

### Demo credentials

| Role | Email | Password |
| --- | --- | --- |
| Homeowner | `homeowner@example.com` | `SolarMatchDemo1!` |
| Installer | `installer@example.com` | `SolarMatchDemo1!` |

Startup does not create these accounts. After the migrations, run this command once per fresh local database from the repository root:

```sh
uv run --locked --env-file .env python backend/manage.py shell <<'PY'
from django.db import transaction
from users.dto.create_account_dto import create_account_adapter
from users.users_service import create_account

with transaction.atomic():
    for role in ("homeowner", "installer"):
        create_account(create_account_adapter.validate_python({
            "type": role, "name": "Demo", "surname": role.capitalize(),
            "email": f"{role}@example.com", "password": "SolarMatchDemo1!",
        }))
PY
```

## Run locally

On `main`, Compose starts only PostgreSQL. Use these steps to run the API and client on your host:

1. Install uv and Docker with Compose.
2. From the repository root, copy `.env.example` to `.env` on the first run.
3. Set `POSTGRES_PASSWORD` in `.env` to a local password.
4. Generate a secret with `uv run --locked python -c 'import secrets; print(secrets.token_urlsafe(64))'`.
5. Set `DJANGO_SECRET_KEY` in `.env` to that value.
6. Start PostgreSQL:

   ```sh
   docker compose up -d postgres
   ```

7. After PostgreSQL accepts connections, start the API from the same directory:

   ```sh
   uv run --locked --env-file .env python backend/manage.py migrate
   uv run --locked --env-file .env python backend/manage.py runserver 127.0.0.1:8000
   ```

8. Open <http://127.0.0.1:8000/api/public/v1/health>. The API returns `{"status": "ok"}`.

9. With Node.js 22.13+ LTS and npm, start the Vue client in a second terminal:

   ```sh
   cd frontend
   cp -n .env.example .env
   npm ci
   npm run dev
   ```

10. Open <http://127.0.0.1:5173/>. See the [frontend guide](frontend/README.md) for checks and the API proxy.

## About SolarMatch

Homeowners publish solar projects, compare quotes, and accept one offer. Installers find open projects and submit offers through the Django API.

`Python 3.12+` · `Django 6.1` · `PostgreSQL 17` · `Pydantic` · `pytest` · `Docker Compose`

[Documentation index: architecture, module contracts, tests, and contributor guide](docs_index.yaml)
