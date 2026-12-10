from django.http import QueryDict

from marketplace.locations.dto.state_list_request_dto import StateListRequestDTO
from marketplace.locations.state_filters import StateFilters
from utils.pagination import PagedFilter, PageRequest


def test_state_code_passes_to_the_paged_filter():
    # Arrange
    query = QueryDict("code=MA&page=2&size=100")

    # Act
    result = StateListRequestDTO.from_query(query).to_filter()

    # Assert
    assert result == PagedFilter(
        PageRequest(page=2, size=100), StateFilters.ByCode("MA")
    )
