# Infrastructure

This module owns shared HTTP behavior and the [base model](models/base_entity.py). The [root URL configuration](../config/urls.py) mounts application routes under `/api/`.

## Routes and access

[ApiRoutes](api_routes.py) creates named Django paths. Each module declares its paths in its own `urls.py`.

| Group | Example prefix | Access |
| --- | --- | --- |
| `ApiRoutes.public().versioned("1")` | `/api/public/v1/` | No session required. |
| `ApiRoutes.authenticated().versioned("1")` | `/api/v1/` | Valid session required. |
| `ApiRoutes.for_role(role).versioned("1")` | `/api/homeowner/v1/` | Valid session and specified role required. |

Pass a string of ASCII digits to `versioned`. This returns a new group. Without `versioned`, the group adds no version segment.
Call `.path(route, view, name=...)` once per operation. Some endpoints include the version in the literal route, such as `/api/me/v1`.

[Configuration](../config/middleware.py) sets the middleware order. Django restores the session and account. The session guard returns an empty `401` before CSRF validation on protected routes.
CSRF checks apply to unsafe methods, even on public routes. Actor middleware calls the [users resolver](../users/README.md#session-and-identity).
The route checks the role before the view. A wrong role returns `403`. The feature service checks record ownership.

Each view accepts one method. `GET /api/public/v1/health` returns `{"status": "ok"}` without a session.
If CSRF checks pass, other methods return `405` with `Allow: GET`. A POST without a valid CSRF token returns `403`.

## Pages

[The request DTO](dto/paged_list_request_dto.py) parses `page` and `size` as ASCII digits. Pages start at `1`. The default size is `25`; the maximum is `100`.
Duplicate, unknown, or invalid parameters return `400`. Each feature adds its own filter criteria.

[The page reader](../utils/pagination.py) reads at most one extra row. Responses contain `items`, `page`, `size`, and `next_page`.
On the last page, `next_page` is `null`. A valid page past the last row returns an empty list.

## HTTP errors

[Exception middleware](middleware/exception_middleware.py) handles exceptions from a view or deferred render in both debug modes.
The JSON response has one `error` object with `code`, `message`, and a new UUID in `reference_id`.

| Status | `code` | `message` |
| --- | --- | --- |
| `400` | `bad_request` | Invalid request. |
| `403` | `forbidden` | Access denied. |
| `404` | `not_found` | Resource not found. |
| `500` | `internal_error` | An unexpected error occurred. |

To find the event, search standard error for `reference_id`. The `solarmatch.http_errors` logger records `http_exception`, level, outcome, status, code, and reference ID.
It excludes request data and exception details. Django suppresses a duplicate status log for the same response. Check this behavior after a Django update.

Direct responses, such as a method rejection, do not use this format. An unmatched URL uses Django's usual response. Access logs do not change.
