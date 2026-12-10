# SolarMatch

## Quick start with Docker Compose

1. Run `docker compose up` from the repository root. No `.env` file is necessary.
2. Open <http://127.0.0.1:5173/>.
3. Sign in with a demo account below.

### Demo logins

| Role | Name | Email | Password |
| --- | --- | --- | --- |
| Homeowner | Maya Chen | `owner1@example.com` | `123` |
| Homeowner | Daniel Brooks | `owner2@example.com` | `123` |
| Installer | Elena Ruiz, SunPeak Solar | `installer1@example.com` | `123` |
| Installer | Noah Patel, BrightRoof Energy | `installer2@example.com` | `123` |
| Installer | Zoe Carter, ClearSky Solar | `installer3@example.com` | `123` |

The demo starts with eight projects and sixteen quotes.

## Docker options

- **Stop:** `docker compose down` keeps the demo data.
- **Custom ports or credentials:** Copy [`.env.example`](.env.example) to `.env`. Keep the same PostgreSQL credentials for an existing database.

**WARNING:** `docker compose down -v` deletes the project volume and all records in it. The next `docker compose up` creates a fresh demo.

## Run the development servers outside Docker

1. Run `docker compose run --rm demo-init` to start PostgreSQL and load the demo.
2. Run `uv run --locked --env-file .env.example python backend/manage.py runserver 127.0.0.1:8000`. If you use a custom `.env`, specify that file instead.
3. Start the client with the [frontend guide](frontend/README.md#run-and-check).

If you change `POSTGRES_HOST_PORT`, set `POSTGRES_PORT` to the same value for Django outside Docker.

## About SolarMatch

Homeowners publish solar projects, compare quotes, and accept one offer. Installers find open projects and submit offers through the Django API.

`Python 3.12+` · `Django 6.1` · `PostgreSQL 17` · `Pydantic` · `pytest` · `Docker Compose`

## Run the backend tests

From the repository root, run `uv run --locked pytest`. The full suite requires Docker for a separate PostgreSQL test database.
For unit tests only, run `uv run --locked pytest -k unit`. Unit tests do not require Docker.

[Documentation index: architecture, module contracts, tests, and contributor guide](docs_index.yaml)
