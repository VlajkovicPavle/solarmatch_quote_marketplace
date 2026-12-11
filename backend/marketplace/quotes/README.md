# Quotes

This module owns offer terms, installer quotes, address access, and homeowner comparison. The [actions module](../actions/README.md) owns acceptance.

## Installer routes

All paths below start with `/api/installer/v1`. Each route uses the installer profile from the session. Writes require a CSRF token.

| Method | Path | Success |
| --- | --- | --- |
| POST | `/projects/{project_id}/quotes` | `201`, with the new pending quote. |
| GET | `/quotes` | `200`, with a [page](../../infrastructure/README.md#pages) of the installer's quotes in ascending ID order. |
| GET | `/quotes/{id}` | `200`, with one owned quote. |
| GET | `/quotes/{id}/address` | `200`, with only `street_address` for an owned, accepted quote on a closed project. |
| PUT | `/quotes/{id}/edit` | `200`, with the replacement terms and calculated price per watt. |
| DELETE | `/quotes/{id}/withdraw` | `204`, with no body. The quote retains its row with status `withdrawn`. |

The list accepts any combination of `status`, `exclude_status`, and `project_id`. The service applies all filters before pagination.
`exclude_status=withdrawn` hides withdrawn quotes. A `project_id` filter alone includes withdrawn quotes for that project.
Detail, address, edit, and withdrawal accept no query parameters.
Withdrawal accepts no body. GET responses prohibit cache storage.

Each quote response contains `id`, `project_id`, the seven offer fields, `status`, and `price_per_watt`. Decimal values are strings.
Quote list and detail responses omit the street address and homeowner note. The address route returns `404` for an open project or a missing, foreign, or nonaccepted quote.
For an accepted quote, use its `project_id` to [read the closed project and its street address](../projects/README.md#read-projects).

## Offer terms

| Field | Input for submission and edit |
| --- | --- |
| `system_size_kw` | Decimal string from `0.001` to `100`, inclusive. |
| `total_price` | Decimal string in whole cents from `0.00` to `1000000.00`, inclusive. |
| `estimated_annual_production_kwh` | Positive, finite decimal string. |
| `panel_manufacturer` | Nonblank text. |
| `panel_count` | Positive JSON integer. |
| `warranty_years` | Nonnegative JSON integer. Zero means no warranty. |
| `message` | Optional text. Omission clears the message. |

[The validator](validators/quote_submission_validator.py) enforces these input limits. Invalid input or extra fields return `400`.
The backend divides `total_price` by `system_size_kw × 1000` and rounds half up to two decimal places. The client cannot supply `price_per_watt`.

For submission, also send `expected_project_revision` as a positive JSON integer. Use the revision from the project the installer reviewed.
The service locks the project before it checks the revision and open status. A missing project returns `404`. A stale revision or closed project returns `409`.
Submission creates a quote at revision `1` and preserves the project. An installer can submit several alternatives.

Edit replaces all terms without an expected revision. Edit and withdrawal each match the ID, installer, and `pending` status in one database update.
A missing or foreign quote returns `404`. An owned quote that is no longer pending returns `409`.
A term change advances the revision once. Identical terms or a status change preserve the revision. If two edits succeed, the later write determines the terms.

## Homeowner comparison

`GET /api/homeowner/v1/projects/{project_id}/quotes` excludes withdrawn quotes before pagination for one owned project. A missing or foreign project returns `404`.
An owned project with no quotes or only withdrawn quotes returns an empty page. Each item adds `revision` to the installer response fields.

Use `sort=total_price` for lowest price first (default), `sort=price_per_watt` for lowest displayed price first, or `sort=warranty_years` for longest warranty first.
The database sorts before pagination and uses ascending quote ID for ties. The response prohibits cache storage.
Use the selected item's `revision` for [acceptance](../actions/README.md).
