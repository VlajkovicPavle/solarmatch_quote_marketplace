from marketplace.locations.models.states_models import State
from marketplace.locations.state_filters import StateFilters
from utils.pagination import Page, PagedFilter, read_page


def find_states(query: PagedFilter[StateFilters.ByCode]) -> Page[State]:
    if not isinstance(query, PagedFilter):
        raise TypeError("Expected a paged state filter.")
    criteria = query.criteria
    states = State.objects.order_by("name", "code")
    if isinstance(criteria, StateFilters.ByCode):
        states = states.filter(code=criteria.code)
    elif criteria is not None:
        raise TypeError("Unsupported state filter.")
    return read_page(states, query.page)


def state_exists(criteria: StateFilters.ByCode) -> bool:
    if not isinstance(criteria, StateFilters.ByCode):
        raise TypeError("Expected a state code filter.")
    return State.objects.filter(code=criteria.code).exists()
