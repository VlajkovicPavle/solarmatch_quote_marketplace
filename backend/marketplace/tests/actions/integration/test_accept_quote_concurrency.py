from functools import partial

import pytest
from django.db import transaction

from marketplace.actions.accept_quote import accept_quote
from marketplace.actions.exceptions.quote_acceptance_conflict import (
    QuoteAcceptanceConflict,
)
from marketplace.models import Quote
from marketplace.projects.models.enums import ProjectStatus
from marketplace.quotes.exceptions.quote_submission_conflict import (
    QuoteSubmissionConflict,
)
from marketplace.quotes.models.enums import QuoteStatus
from test_infrastructure.postgres_concurrency import assert_write_is_blocked

pytestmark = pytest.mark.django_db(
    transaction=True, available_apps=["users", "marketplace", "django.contrib.sessions"]
)


def acceptance(project, offer):
    return partial(accept_quote, project.owner_id, project.pk, offer.pk, offer.revision)


def assert_closed(project, expected_offers):
    project_revision = project.revision
    original_update = project.updated_at
    project.refresh_from_db()
    assert project.status == ProjectStatus.CLOSED
    assert project.revision == project_revision
    assert project.updated_at > original_update
    offers = Quote.objects.filter(project=project).order_by("pk")
    assert list(offers.values_list("pk", "status", "revision")) == expected_offers


def test_competing_acceptance_cannot_choose_a_second_winner(
    owned_project, submit_offer
):
    # Arrange
    selected = submit_offer(owned_project)
    alternative = submit_offer(owned_project)
    alternative.revision += 1
    alternative.save(update_fields=["revision"])
    first = acceptance(owned_project, selected)
    second = acceptance(owned_project, alternative)

    # Act and Assert
    with transaction.atomic():
        first()
        assert_write_is_blocked(second)
    with pytest.raises(
        QuoteAcceptanceConflict, match=QuoteAcceptanceConflict.PROJECT_CLOSED
    ):
        second()

    # Assert
    assert_closed(
        owned_project,
        [
            (selected.pk, QuoteStatus.ACCEPTED, selected.revision),
            (alternative.pk, QuoteStatus.DECLINED, alternative.revision),
        ],
    )


def test_accept_first_rejects_concurrent_submission(owned_project, submit_offer):
    # Arrange
    selected = submit_offer(owned_project)
    accept = acceptance(owned_project, selected)
    submit = partial(submit_offer, owned_project)

    # Act and Assert
    with transaction.atomic():
        accept()
        assert_write_is_blocked(submit)
    with pytest.raises(
        QuoteSubmissionConflict, match=QuoteSubmissionConflict.PROJECT_CLOSED
    ):
        submit()

    # Assert
    assert_closed(
        owned_project, [(selected.pk, QuoteStatus.ACCEPTED, selected.revision)]
    )


def test_submit_first_declines_the_concurrent_alternative(owned_project, submit_offer):
    # Arrange
    selected = submit_offer(owned_project)
    accept = acceptance(owned_project, selected)

    # Act and Assert
    with transaction.atomic():
        alternative = submit_offer(owned_project)
        assert_write_is_blocked(accept)
    accept()

    # Assert
    assert_closed(
        owned_project,
        [
            (selected.pk, QuoteStatus.ACCEPTED, selected.revision),
            (alternative.pk, QuoteStatus.DECLINED, alternative.revision),
        ],
    )
