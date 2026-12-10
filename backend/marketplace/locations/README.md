# Locations

This module owns the state catalog. The [initial marketplace migration](../migrations/0001_initial.py) loads the state codes and names.

`GET /api/locations/v1/states?code=MA&page=1&size=10` returns states for either authenticated role. Each item contains `code` and `name`.
The optional `code` filter requires two uppercase ASCII letters. Without this filter, the service reads a page from the whole catalog.

[The service](locations_service.py) sorts by name, then code. A valid code without a match returns an empty page.
See the [shared page contract](../../infrastructure/README.md#pages) for limits, errors, and response fields.

For project validation, use `state_exists(StateFilters.ByCode(...))`. This checks one unique code without a page query.
The catalog does not associate ZIP codes with states or verify postal delivery.
