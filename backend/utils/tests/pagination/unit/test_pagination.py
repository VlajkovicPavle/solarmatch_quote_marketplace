from dataclasses import FrozenInstanceError

import pytest

from utils.pagination import PagedFilter, PageRequest


@pytest.mark.parametrize(("page", "size"), [(0, 1), (1, 0), (1, 101)])
def test_page_request_rejects_out_of_range_values(page, size):
    # Arrange: the parameters supply an invalid page or size.
    # Act and Assert
    with pytest.raises(ValueError):
        PageRequest(page=page, size=size)


def test_paged_filter_is_immutable():
    # Arrange
    query = PagedFilter(page=PageRequest(page=1), criteria="original")

    # Act and Assert
    with pytest.raises(FrozenInstanceError):
        query.criteria = "changed"
