from django.db.models import Q

from marketplace.locations.models.states_models import State
from marketplace.locations.state_filters import StateFilters
from utils.pagination import Page, PagedFilter, read_page


def find_states(
    query: PagedFilter[StateFilters.ByCode | StateFilters.BySearch],
) -> Page[State]:
    if not isinstance(query, PagedFilter):
        raise TypeError("Expected a paged state filter.")
    criteria = query.criteria
    states = State.objects.order_by("name", "code")
    if criteria is not None and not isinstance(
        criteria, (StateFilters.ByCode, StateFilters.BySearch)
    ):
        raise TypeError("Unsupported state filter.")
    if criteria is not None and criteria.code is not None:
        states = states.filter(code=criteria.code)
    if isinstance(criteria, StateFilters.BySearch):
        states = states.filter(
            Q(name__icontains=criteria.search) | Q(code__icontains=criteria.search)
        )
    return read_page(states, query.page)


def state_exists(criteria: StateFilters.ByCode) -> bool:
    if not isinstance(criteria, StateFilters.ByCode):
        raise TypeError("Expected a state code filter.")
    return State.objects.filter(code=criteria.code).exists()
