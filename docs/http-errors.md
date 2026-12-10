# HTTP errors

When Django passes a view or deferred render exception to the exception hook,
SolarMatch returns JSON in both debug modes. The response has one `error` object
with three fields: `code`, `message`, and `reference_id`.

| HTTP status | `code` | `message` |
| --- | --- | --- |
| 400 | `bad_request` | Invalid request. |
| 403 | `forbidden` | Access denied. |
| 404 | `not_found` | Resource not found. |
| 500 | `internal_error` | An unexpected error occurred. |

Each response has a new UUID in `reference_id`. To find the diagnostic record,
search standard error logs for that `reference_id` in the `http_exception` event.
The `solarmatch.http_errors` logger emits one JSON record with `level`, `event`,
`outcome`, `status`, `code`, and `reference_id`. This record has no exception
details or request data. Use separate evidence to determine the cause.

Django retains its normal responses and diagnostics outside the exception hook.
For example, an unmatched URL or a direct `/api/public/v1/health` method rejection does not
receive this JSON format. Django skips the duplicate status summary for the
same response. A new response with the same error status still gets Django's
normal summary. Access logs do not change. Verify this response-specific
behavior of `log_response` after a Django update.
