from http import HTTPStatus

import pytest

from marketplace.projects.models.enums import ProjectStatus
from users.models import HomeownerUser, InstallerUser, User

pytestmark = pytest.mark.django_db

PROJECTS_URL = "/api/v1/projects"


@pytest.fixture
def homeowner():
    return User.objects.create(
        homeowner=HomeownerUser.objects.create(id=101),  # Distinct from the account ID.
        email="owner@example.com",
        name="Alice",
        surname="Lane",
    )


@pytest.fixture
def installer():
    return User.objects.create(
        installer=InstallerUser.objects.create(),
        email="installer@example.com",
        name="Ben",
        surname="Lane",
    )


def test_homeowner_pages_contain_only_own_projects(client, homeowner, create_project):
    # Arrange
    other_owner = HomeownerUser.objects.create()
    create_project(other_owner)
    first = create_project(homeowner.homeowner)
    create_project(other_owner)
    second = create_project(homeowner.homeowner, status=ProjectStatus.CLOSED)
    client.force_login(homeowner)

    # Act
    first_page = client.get(PROJECTS_URL, {"size": 1})
    last_page = client.get(PROJECTS_URL, {"size": 1, "page": 2})
    empty_page = client.get(PROJECTS_URL, {"size": 1, "page": 3})

    # Assert
    for response in (first_page, last_page, empty_page):
        assert response.status_code == HTTPStatus.OK
    assert first_page.json() == {
        "type": "homeowner",
        "items": [
            {
                "id": first.pk,
                "revision": 1,
                "status": "open",
                "street_address": first.street_address,
                "note": first.note,
                "zip_code": "02108",
                "state": "MA",
                "average_monthly_electric_bill": "125.50",
                "roof_type": "metal",
            }
        ],
        "page": 1,
        "size": 1,
        "next_page": 2,
    }
    (last_item,) = last_page.json()["items"]
    assert (last_item["id"], last_item["status"]) == (second.pk, "closed")
    assert last_page.json()["next_page"] is None
    assert empty_page.json()["type"] == "homeowner"
    assert empty_page.json()["items"] == []


def test_installer_browse_omits_private_fields_and_closed_projects(
    client, installer, create_project
):
    # Arrange
    owner = HomeownerUser.objects.create()
    create_project(owner, status=ProjectStatus.CLOSED)
    create_project(owner, state="NY")
    match = create_project(HomeownerUser.objects.create())
    client.force_login(installer)

    # Act
    filtered = client.get(PROJECTS_URL, {"state": "MA", "size": 1})
    empty_page = client.get(PROJECTS_URL, {"state": "MA", "size": 1, "page": 2})

    # Assert
    assert filtered.status_code == empty_page.status_code == HTTPStatus.OK
    assert filtered.json()["type"] == "installer"
    assert filtered.json()["items"] == [
        {
            "id": match.pk,
            "revision": 1,
            "zip_code": "02108",
            "state": "MA",
            "average_monthly_electric_bill": "125.50",
            "roof_type": "metal",
        }
    ]
    assert filtered.json()["next_page"] is None
    assert empty_page.json()["type"] == "installer"
    assert empty_page.json()["items"] == []
