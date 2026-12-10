# SolarMatch

Homeowners publish solar projects, compare quotes, and accept one offer. Installers find open projects and submit offers through the Django API.

`Python 3.12+` · `Django 6.1` · `PostgreSQL 17` · `Pydantic` · `pytest` · `Docker Compose`

## Run locally

Docker with Compose is the only prerequisite. From the repository root:

1. Start the app:

   ```sh
   docker compose up
   ```

2. When Vite is ready, open <http://127.0.0.1:5173/>. The health endpoint is available at <http://127.0.0.1:5173/api/public/v1/health>.

The `demo-init` service applies the migrations and loads the demo before the API starts.

Neither service needs a local `.env` file. The root [`.env.example`](.env.example) lists the public local defaults.
Copy it to `.env` to override the credentials, `FRONTEND_PORT`, or `POSTGRES_HOST_PORT`. Published ports bind to `127.0.0.1`.
PostgreSQL applies its initial credentials when it creates a database. Use the same database credentials on subsequent starts.

### Demo logins

The password for all five accounts is **`123`**.

| Role | Name | Email |
| --- | --- | --- |
| Homeowner | Maya Chen | `owner1@example.com` |
| Homeowner | Daniel Brooks | `owner2@example.com` |
| Installer | Elena Ruiz, SunPeak Solar | `installer1@example.com` |
| Installer | Noah Patel, BrightRoof Energy | `installer2@example.com` |
| Installer | Zoe Carter, ClearSky Solar | `installer3@example.com` |

Maya owns four projects in Massachusetts. Daniel owns four in California. Use either account for an independent trial.

| Project per homeowner | Initial state |
| --- | --- |
| Compare | Three installers each offer a pending quote. The lowest total and the lowest price per watt belong to different offers. |
| Edit or withdraw | Elena offers two alternatives. Noah offers one. Zoe can submit her first offer. |
| First quote | The project is open and has no quotes. |
| Completed | One accepted quote and one declined quote. Elena wins Maya's project; Noah wins Daniel's. Only the winner has installer access to the street address. |

The seed creates five accounts, eight projects, and sixteen quotes in one transaction.
If all five email addresses exist, it preserves the data. If only some exist, it reports a conflict.

### Stop or reset the demo

`docker compose down` stops the app and retains all data in the project’s `postgres_data` volume. Docker manages this volume.
The volume starts empty on the first run; Compose does not copy databases from older anonymous volumes.

**WARNING:** `docker compose down -v` deletes the project volume and all records in it. For a fresh demo, repeat the startup after this command.

### Run the development servers outside Docker

1. Copy `.env.example` to `.env` if no root `.env` exists.
2. Run `docker compose up -d --wait postgres`.
3. Run `uv run --locked --env-file .env python backend/manage.py migrate`.
4. Run `uv run --locked --env-file .env python backend/manage.py runserver 127.0.0.1:8000`.
5. Start the client with the [frontend guide](frontend/README.md#run-and-check).

If you change `POSTGRES_HOST_PORT`, set `POSTGRES_PORT` to the same value for Django outside Docker.

## Run the backend tests

From the repository root, run `uv run --locked pytest`. The full suite requires Docker for a separate PostgreSQL test database.
For unit tests only, run `uv run --locked pytest -k unit`. Unit tests do not require Docker.

[Documentation index: architecture, module contracts, tests, and contributor guide](docs_index.yaml)

## TODO

- [ ] Add the marketplace screens and their Vitest tests to the Vue scaffold.
