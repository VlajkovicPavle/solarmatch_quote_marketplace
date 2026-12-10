# Users schema

Django discovers the models through `backend/users/models/__init__.py`.
Each entity has its own `*_models.py` file under `backend/users/models/`.
`AUTH_USER_MODEL` is `users.User`. The initial migration is `users.0001_initial`.

## Account and profile constraints

- `User`, `HomeownerUser`, and `InstallerUser` inherit a database-generated
  integer ID from `BaseEntity` in `backend/infrastructure/models/base_entity.py`.
- Each account must reference one existing profile. PostgreSQL enforces
  `num_nonnulls(homeowner_id, installer_id) = 1` and a unique constraint on
  each reference. There is no stored role.
- A unique index on `LOWER(email)` prevents email duplicates that differ only
  in case. Email is the sign-in identifier. There is no username field.
- The Django user model provides a password hash field and omits `last_login`.
- `public.users` stores `name` and `surname` as required text. PostgreSQL
  rejects `NULL` and empty strings for both fields.
- `public.installer_users` stores `company_name` as optional text. It accepts
  `NULL` and has no default.

## Registration service

```python
from users.dto.create_account_dto import create_account_adapter
from users.users_service import create_account

dto = create_account_adapter.validate_python(payload)
user = create_account(dto)
```

Supply `type` (`homeowner` or `installer`), `name`, `surname`, `email`, and
`password`. The adapter trims both names and rejects blank values. It uses
Pydantic `EmailStr` and limits the email to 254 characters. The password must
be nonblank and retains its exact value before the hash.

Only installers can supply `company_name`. A company name must be nonblank text.
If the installer omits the field or supplies `null`, the DTO uses `None`
and the service stores SQL `NULL`. The adapter rejects extra keys.
The DTO rejects a null character (`U+0000`) in `name`, `surname`, or `company_name`.
Invalid input raises `pydantic.ValidationError`. Do not log raw error details;
they can contain the password.

The service returns the new `User`. It uses Django's password hash and inserts
one profile and one account in one transaction. An account insert failure also
rolls back the profile. The service translates only a PostgreSQL `UniqueViolation`
on `users_email_ci_unique` into `users.exceptions.duplicate_email.DuplicateEmail`.
This also applies when two transactions race. Other database errors propagate.
Only the outermost commit triggers the JSON `INFO` message. It contains
`event: account_create`, `outcome: success`, `user_id`, and `role`.
This service does not create a session.

## User lookup and summary

Import `UserFilter` and `UserFilters` from `users.user_filters`.

`users.users_service.find_user(criteria: UserFilter)` accepts one immutable filter:
`UserFilters.ById(user_id=...)` or `UserFilters.ByEmail(email=...)`. It returns a
`User` for a match and `None` for a miss. An unsupported filter raises `TypeError`.
`verify_credentials` uses `ByEmail`. The lookup applies SQL `LOWER` to both the
email column and the supplied email.

`users.dto.user_summary_dto.from_user(user)` accepts a `User` and returns a
`UserSummaryDTO`. Both variants contain `id`, `email`, `name`, `surname`,
and `type`. The `installer` variant also contains `company_name` as text or
`None`. The `homeowner` variant omits `company_name`.

The converter does not authenticate the user or expose an HTTP route.

## Sessions

`users.session.session_service.start_session(request, verified_user)` accepts the user
from `users.users_service.verify_credentials`. Django stores the session in PostgreSQL.
The browser receives a persistent `sessionid` cookie with `HttpOnly` and
`SameSite=Lax`. Each request with a valid, nonempty session renews both the
cookie and the database expiry for two hours if the response status is below
500 and the session remains nonempty. This includes ordinary GET requests.
After two hours without renewal, the session expires. No refresh route or
separate refresh token is necessary.
Django rotates the CSRF token at login and sends the `csrftoken` cookie.
`end_session(request)` removes only the current session.

`SessionMiddleware` supplies the session. `AuthenticationMiddleware` supplies
the user. `SessionLoginRequiredMiddleware` requires an authenticated user for
each resolved view by default. It returns an empty `401` response without a redirect.
`GET /api/public/v1/health` requires neither a session nor a CSRF token. A POST without a valid CSRF token returns `403`.
For any method other than GET, the view returns `405` with `Allow: GET` if the request passes CSRF validation.

`users.session.session_backend.SessionBackend` calls `find_user(UserFilters.ById(user_id=user_id))`
to restore the user by primary key. It does not verify credentials or require a
Django authentication manager. Django stores the backend path in each authenticated
session. Users with sessions that reference the old backend path must sign in again.
Django reports `auth.W004` because the `email` field has no field-level unique
constraint. The `users_email_ci_unique` index enforces case-insensitive
uniqueness, and the credential service uses the same case-insensitive lookup.

## Request actor

After the session and CSRF checks pass, `ActorMiddleware` sets `request.actor`
before each view. For an authenticated user, the actor is immutable. Controllers
use `from users.access.actor import Role` and compare `request.actor.role`
with `Role.HOMEOWNER` or `Role.INSTALLER`. Their string values are `homeowner`
and `installer`, respectively. The actor's `profile_id` is the corresponding foreign key
from the user, not the account ID. The middleware does not query the profile.
If both profile IDs exist or neither exists, the request returns `500` before
the view runs.

For an anonymous request to a public view, `request.actor` is `None`.
For an anonymous request to a protected view, the session guard still returns `401`.

## HTTP endpoints

| Method and path | Session required | Success |
| --- | --- | --- |
| `GET /api/public/v1/csrf` | No | `204`, with the `csrftoken` cookie. |
| `POST /api/public/v1/register` | No | `201`. Creates an account but does not start a session. |
| `POST /api/public/v1/login` | No | `204`. Starts a session for the verified user. |
| `POST /api/logout/v1` | Yes | `204`. Ends the current session. |
| `GET /api/me/v1` | Yes | `200`, with the current user's summary as JSON. |

All success responses except `/api/me/v1` have an empty body. The CSRF and
user summary responses prohibit cache storage.

Request `/api/public/v1/csrf` before the first POST. Send the cookie and its value
in the `X-CSRFToken` header with each POST. After login, use the new cookie
value. Django rejects a failed CSRF check with `403`.

The registration and login views parse the request body as JSON. Neither view
checks the media type. Registration accepts the account fields described above.
Login accepts only `email` and `password`. Malformed JSON or a body that fails
DTO validation returns `400`.
These responses use the [HTTP error format](http-errors.md).
The registration view returns `409` only for `DuplicateEmail`. Incorrect credentials
return `401`. Both responses have an empty body. A protected route without a
valid session returns an empty `401` before the CSRF check.

## Initial migration and reversal

The initial migration targets a fresh database with the `public` schema.
The `User` model names `public.users` explicitly. The profile table names
`homeowner_users` and `installer_users` use the project's default PostgreSQL
search path, which places both tables in `public`. The migration does not
create schemas or convert an earlier users schema.

**WARNING: A successful reversal permanently deletes all account and profile data.**

Django reverses its standard `CreateModel` operations and drops the three
tables. The migration has no custom rollback guards.

## Profile deletion

Both profile links use Django's `DB_CASCADE`. Django creates native
`ON DELETE CASCADE` foreign keys from `public.users` to the profile tables.
PostgreSQL deletes the account when Django or direct SQL deletes its profile.
An account delete does not delete its profile.

## Timestamps

`BaseEntity` defines `created_at` on all three tables. PostgreSQL supplies the
statement timestamp when an insert omits this field. The database default does
not prevent an explicit value or a later update. There is no `updated_at`
field or timestamp trigger.

An isolated PostgreSQL check confirmed that all three `created_at` columns
use `timestamptz`. For both account types, a read after registration returned
the original UTC instant for each user and profile timestamp.
