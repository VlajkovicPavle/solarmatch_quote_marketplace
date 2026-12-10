# Projects

This module owns homeowner projects and their visibility. [The service](projects_service.py) applies access rules before it reads a page or changes a project.

## Read projects

`GET /api/v1/projects` returns a [page](../../infrastructure/README.md#pages) in ascending project ID order. The extra `type` field identifies the session role, even on an empty page.

| Role | Rows | Fields |
| --- | --- | --- |
| `homeowner` | Own projects, open or closed. | `id`, `revision`, `state`, `zip_code`, `roof_type`, `average_monthly_electric_bill`, `status`, `street_address`, `note` |
| `installer` | All open projects. Optional exact filter: `state=MA`. | `id`, `revision`, `state`, `zip_code`, `roof_type`, `average_monthly_electric_bill` |

The installer query excludes the street address and the note. Only the [accepted quote address route](../quotes/README.md#installer-routes) can disclose the address to an installer.
An identity parameter or a homeowner state filter returns `400`.

`GET /api/projects/v1/roof-types` returns `roof_types` for either authenticated role. Each item has a `value` and a `label`.
The service reads the fixed enum in declaration order. This operation needs no database query or page parameters.

## Create, edit, or delete

These routes require a homeowner session and a CSRF token. The session supplies the owner ID.

| Method | Path under `/api/homeowner/v1` | Success |
| --- | --- | --- |
| POST | `/projects` | `201`, with the new open project at revision `1`. |
| PUT | `/projects/{id}/edit` | `200`, with the current project and revision. |
| DELETE | `/projects/{id}/delete?expected_revision=5` | `204`, with no body. The service permanently deletes the project. |

POST and PUT return the homeowner fields from the table above. Supply these editable fields:

- `state`: a supported two-letter [state code](../locations/README.md).
- `zip_code`: a string of five ASCII digits. Keep leading zeros.
- `street_address`: nonblank text.
- `roof_type`: a value from the roof type list.
- `average_monthly_electric_bill`: a decimal string in whole cents, for example `"125.50"`. Zero is valid. Negative or nonfinite values are invalid.
- `note`: optional text, up to 1,000 characters. Omission or `null` selects an empty note.

PUT replaces all editable fields. Include `expected_revision` as a positive JSON integer. For DELETE, send it once in the query and omit the body.
A missing or invalid revision returns `400`. A missing project and another owner's project both return `404`.

Edit and delete lock the owner's project. A stale revision, a closed project, or any quote, even a withdrawn quote, returns `409` without a change.
Each edit that changes a field advances the revision once. An identical edit preserves the revision and `updated_at`.
