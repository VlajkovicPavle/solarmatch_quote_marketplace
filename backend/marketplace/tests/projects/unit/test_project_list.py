import pytest
from django.core.exceptions import BadRequest
from django.http import QueryDict

from marketplace.projects.dto.project_list_request_dto import ProjectListRequestDTO
from marketplace.projects.project_filters import ProjectFilters
from marketplace.projects.projects_service import find_projects
from users.access.actor import Actor, Role
from utils.pagination import PagedFilter, PageRequest


def test_state_filter_requires_two_letter_code():
    # Arrange
    query = QueryDict("state=Massachusetts")

    # Act and Assert
    with pytest.raises(BadRequest):
        ProjectListRequestDTO.from_query(query)


def test_homeowner_cannot_filter_by_state():
    # Arrange
    actor = Actor(role=Role.HOMEOWNER, profile_id=1)
    query = PagedFilter(PageRequest(page=1), ProjectFilters.ByState("MA"))

    # Act and Assert
    with pytest.raises(BadRequest):
        find_projects(actor, query)
