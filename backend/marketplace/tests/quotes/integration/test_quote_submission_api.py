from http import HTTPStatus

import pytest

from marketplace.models import Quote
from marketplace.projects.models.enums import ProjectStatus

pytestmark = pytest.mark.django_db


@pytest.mark.parametrize(
    ("revision", "status"),
    [(2, ProjectStatus.OPEN), (1, ProjectStatus.CLOSED)],
    ids=["stale-revision", "closed-project"],
)
def test_conflict_does_not_create_quote(
    project, post_offer, offer_fields, revision, status
):
    # Arrange
    project.revision = revision
    project.status = status
    project.save(update_fields=["revision", "status"])

    # Act
    response = post_offer(offer_fields)

    # Assert
    assert response.status_code == HTTPStatus.CONFLICT
    assert not Quote.objects.exists()
