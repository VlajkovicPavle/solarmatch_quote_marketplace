import pytest
from django.core.exceptions import BadRequest
from django.http import QueryDict

from infrastructure.dto.paged_list_request_dto import PagedListRequestDTO
from utils.pagination import PagedFilter, PageRequest


class UnfilteredListRequest(PagedListRequestDTO[None]):
    def _criterion(self) -> None:
        return None


def test_empty_query_uses_first_page_and_default_size():
    # Arrange
    query = QueryDict("")

    # Act
    result = UnfilteredListRequest.from_query(query).to_filter()

    # Assert
    assert result == PagedFilter(PageRequest(page=1, size=25))


@pytest.mark.parametrize("params", ["page=1&page=2", "size=1&size=2"])
def test_rejects_duplicate_pagination_parameters(params):
    # Arrange
    query = QueryDict(params)

    # Act and Assert
    with pytest.raises(BadRequest):
        UnfilteredListRequest.from_query(query)
