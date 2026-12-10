from http import HTTPStatus

import pytest

from marketplace.actions.accept_quote import accept_quote
from marketplace.models import Project, Quote
from marketplace.quotes.models.enums import QuoteStatus
from users.models import HomeownerUser, User

pytestmark = pytest.mark.django_db


@pytest.fixture
def assert_rejected(client, owned_project, submit_offer):
    account = User.objects.create(
        homeowner_id=owned_project.owner_id,
        email="homeowner@example.com",
        name="Alice",
        surname="Lee",
    )
    client.force_login(account)
    # A rejection must also preserve other pending offers on the project.
    submit_offer(owned_project)

    def check(status, project_id, quote_id, revision, query=""):
        before = action_state()
        response = client.post(
            f"/api/homeowner/v1/projects/{project_id}/quotes/{quote_id}/accept{query}",
            {"expected_quote_revision": revision},
            content_type="application/json",
        )

        assert response.status_code == status
        assert action_state() == before

    return check


def action_state():
    return (
        list(
            Project.objects.order_by("pk").values_list(
                "pk", "status", "revision", "updated_at"
            )
        ),
        list(Quote.objects.order_by("pk").values_list("pk", "status", "revision")),
    )


def test_another_homeowners_project_is_not_found(
    create_project, submit_offer, assert_rejected
):
    # Arrange
    foreign_project = create_project(HomeownerUser.objects.create())
    offer = submit_offer(foreign_project)

    # Act and Assert
    assert_rejected(HTTPStatus.NOT_FOUND, foreign_project.pk, offer.pk, offer.revision)


def test_quote_from_another_project_is_not_found(
    owned_project, create_project, submit_offer, assert_rejected
):
    # Arrange
    other_project = create_project(owned_project.owner)
    other_offer = submit_offer(other_project)

    # Act and Assert
    assert_rejected(
        HTTPStatus.NOT_FOUND, owned_project.pk, other_offer.pk, other_offer.revision
    )


def test_missing_quote_is_not_found(owned_project, assert_rejected):
    # Arrange
    missing_id = 0

    # Act and Assert
    assert_rejected(HTTPStatus.NOT_FOUND, owned_project.pk, missing_id, revision=1)


def test_missing_project_is_not_found(owned_project, submit_offer, assert_rejected):
    # Arrange
    offer = submit_offer(owned_project)
    missing_id = 0

    # Act and Assert
    assert_rejected(HTTPStatus.NOT_FOUND, missing_id, offer.pk, offer.revision)


def test_stale_quote_revision_conflicts(owned_project, submit_offer, assert_rejected):
    # Arrange
    offer = submit_offer(owned_project)
    reviewed_revision = offer.revision
    Quote.objects.filter(pk=offer.pk).update(revision=reviewed_revision + 1)

    # Act and Assert
    assert_rejected(HTTPStatus.CONFLICT, owned_project.pk, offer.pk, reviewed_revision)


def test_withdrawn_quote_conflicts(owned_project, submit_offer, assert_rejected):
    # Arrange
    offer = submit_offer(owned_project)
    Quote.objects.filter(pk=offer.pk).update(status=QuoteStatus.WITHDRAWN)

    # Act and Assert
    assert_rejected(HTTPStatus.CONFLICT, owned_project.pk, offer.pk, offer.revision)


def test_repeat_acceptance_conflicts(owned_project, submit_offer, assert_rejected):
    # Arrange
    offer = submit_offer(owned_project)
    accept_quote(owned_project.owner_id, owned_project.pk, offer.pk, offer.revision)

    # Act and Assert
    assert_rejected(HTTPStatus.CONFLICT, owned_project.pk, offer.pk, offer.revision)


def test_query_parameter_is_not_an_acceptance_input(
    owned_project, submit_offer, assert_rejected
):
    # Arrange
    offer = submit_offer(owned_project)

    # Act and Assert
    assert_rejected(
        HTTPStatus.BAD_REQUEST, owned_project.pk, offer.pk, offer.revision, "?x=1"
    )
