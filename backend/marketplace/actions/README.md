# Actions: accept a quote

This module owns operations that change both a project and its quotes. [Quote comparison](../quotes/README.md#homeowner-comparison) supplies the revision that the homeowner reviewed.

## Request

`POST /api/homeowner/v1/projects/{project_id}/quotes/{quote_id}/accept`

Use a homeowner session and a CSRF token. Send one positive JSON integer, for example `{"expected_quote_revision": 3}`. Do not send query parameters or other fields.

| Status | Result |
| --- | --- |
| `204` | The action accepts the selected quote, declines the other pending quotes, and closes the project. The body is empty. |
| `400` | The request has an invalid body, revision, extra field, or query parameter. |
| `404` | The homeowner does not own the project, or the project does not exist. On an open project, the selected quote must exist on that project. |
| `409` | The project is closed, the quote is no longer pending, or its revision differs. Read the comparison again. |

## Transaction

[The service](accept_quote.py) locks the homeowner's project first. On an open project, it then locks the selected quote and checks its status and revision.
One transaction updates the selected quote, the other pending quotes, and the project. A failure reverses all writes.

Alternative offers from the same installer also become `declined`. Withdrawn quotes retain their status. Closure changes the project timestamp. Status changes preserve project and quote revisions.
A repeat request after success returns `409`. Only the installer with the accepted quote can now read the street address.

Quote submission uses the same project lock. If submission commits first, acceptance can decline the new quote. If acceptance commits first, submission cannot add a quote.
The database also limits each project to one accepted quote. The service records success only after commit.

See the [acceptance tests](../tests/actions/) for competing writes, rollback, and the live HTTP flow.
The [HTTP smoke chains](../tests/actions/e2e/marketplace-smoke.http) include commands for a disposable PostgreSQL 17 database. Enable the optional closure fault to check the `500` response and read both quotes after rollback.
