# Users

This module owns accounts, profiles, sessions, and actor identity. [The routes](urls.py) expose five operations.

| Method and path | Success | Effect |
| --- | --- | --- |
| `GET /api/public/v1/csrf` | `204` | Supplies the `csrftoken` cookie. |
| `POST /api/public/v1/register` | `201` | Creates an account without a session. |
| `POST /api/public/v1/login` | `204` | Starts a session and rotates the CSRF token. |
| `GET /api/me/v1` | `200` | Returns the current account summary. Requires a session. |
| `POST /api/logout/v1` | `204` | Ends only the current session. Requires a session. |

Only the summary has a success response body. The CSRF and summary responses prohibit cache storage.

1. Request the CSRF cookie before the first POST.
2. Send the cookie and its value in `X-CSRFToken` with each unsafe request.
3. After login, use the new token.

## Registration and credentials

Supply `type` (`homeowner` or `installer`), `name`, `surname`, `email`, and `password`. The account DTO trims both names and rejects blank names.
The email must pass `EmailStr` validation and fit within 254 characters. The password must contain a nonspace character. Django hashes the exact password text.

Only an installer can supply `company_name`. Omission and `null` both yield SQL `NULL`. A supplied name must contain a nonspace character.
The DTO rejects extra fields and null characters in names or company names. Never record raw validation errors that can contain a password.

`create_account_adapter` validates the registration payload. [The service](users_service.py) creates one profile and one account in one transaction.
Only a violation of `users_email_ci_unique` maps to `DuplicateEmail` (`409`). Other database errors propagate. After commit, `account_create` records the user ID and role.

Login accepts only `email` and `password`. `verify_credentials` uses a case-insensitive email lookup. Incorrect credentials return an empty `401`.
Registration and login parse JSON without a media type check. Invalid JSON or DTO input returns `400` in the [HTTP error format](../infrastructure/README.md#http-errors).

## Session and identity

Django stores sessions in PostgreSQL. The persistent `sessionid` cookie uses `HttpOnly` and `SameSite=Lax`.
Each request with a valid, nonempty session renews the two-hour expiry if the response status is below `500` and the session remains nonempty.
The [session backend](session/session_backend.py) restores accounts by primary key. A session that references an obsolete backend path requires a new login.

`find_user` accepts `UserFilters.ById` or `UserFilters.ByEmail`. It returns a `User` or `None`. An unsupported filter raises `TypeError`.
The [summary factory](dto/user_summary_dto.py) returns `id`, `email`, `name`, `surname`, and `type`. Only installer summaries contain `company_name` (text or `null`).

After the session and CSRF checks, infrastructure calls the [actor resolver](access/actor_resolver.py).
`request.actor` carries the role and **profile ID** from the account, without a profile query. An anonymous public request has no actor.
Two profile IDs or no profile ID on an authenticated account cause an internal error.

## Database contract

`AUTH_USER_MODEL` is `users.User`. [The model exports](models/__init__.py) make all three entities visible to Django.
In `public.users`, PostgreSQL requires exactly one profile reference and a unique reference to each profile. There is no separate role column.
The unique index on `LOWER(email)` prevents case-only duplicates. Django reports `auth.W004` because the field itself has no unique constraint.
The account requires nonempty names. The installer profile accepts a nullable company name.

The three tables inherit the ID and `created_at` from `BaseEntity`. PostgreSQL supplies the statement timestamp when an insert omits `created_at`.
The columns use `timestamptz`. These tables have no `updated_at` column or timestamp trigger.

**WARNING:** Deletion of a profile also deletes its account through `ON DELETE CASCADE`. Deletion of the account alone retains its profile.

**WARNING:** Reversal of [the initial migration](migrations/0001_initial.py) drops all three tables and their data. The migration expects a fresh `public` schema.
