# Locations

This module owns the state catalog. The [initial marketplace migration](../migrations/0001_initial.py) loads the state codes and names.

`GET /api/locations/v1/states?code=MA&page=1&size=10` returns states for either authenticated role. Each item contains `code` and `name`.
The optional `code` filter requires an exact match on two uppercase ASCII letters.
The optional `search` filter matches a substring of the state name or code without regard to case. For example, `?search=HAMP` matches New Hampshire.
If both filters are present, each result must match both. An empty `search` adds no constraint.

[The service](locations_service.py) applies the filters before pagination and sorts by name, then code. A query without a match returns an empty page.
See the [shared page contract](../../infrastructure/README.md#pages) for limits, errors, and response fields.

For project validation, use `state_exists(StateFilters.ByCode(...))`. This checks one unique code without a page query.
The catalog does not associate ZIP codes with states or verify postal delivery.
