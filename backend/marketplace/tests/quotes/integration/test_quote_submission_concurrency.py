from functools import partial
from http import HTTPStatus

import pytest
from django.db import transaction

from marketplace.models import Quote
from marketplace.projects.dto.project_edit_dto import ProjectEditDTO
from marketplace.projects.exceptions.project_write_conflict import ProjectWriteConflict
from marketplace.projects.projects_service import edit_project
from marketplace.quotes.dto.quote_submission_dto import QuoteSubmissionDTO
from marketplace.quotes.exceptions.quote_submission_conflict import (
    QuoteSubmissionConflict,
)
from marketplace.quotes.quotes_service import create_quote
from test_infrastructure.postgres_concurrency import assert_write_is_blocked

pytestmark = pytest.mark.django_db(
    transaction=True, available_apps=["users", "marketplace", "django.contrib.sessions"]
)


@pytest.fixture
def change_address(project):
    edit = ProjectEditDTO(
        expected_revision=project.revision,
        state=project.state_id,
        zip_code=project.zip_code,
        roof_type=project.roof_type,
        average_monthly_electric_bill=str(project.average_monthly_electric_bill),
        street_address="21 New Street",
        note=project.note,
    )
    return partial(edit_project, project.owner_id, project.pk, edit)


def quote_write(project, installer_account, fields):
    offer = QuoteSubmissionDTO.model_validate(fields)
    return partial(create_quote, installer_account.installer_id, project.pk, offer)


def test_edit_first_rejects_stale_offer(
    project, change_address, installer_account, offer_fields
):
    # Arrange
    submit = quote_write(project, installer_account, offer_fields)

    # Act and Assert
    with transaction.atomic():
        change_address()
        assert_write_is_blocked(submit)
    with pytest.raises(QuoteSubmissionConflict):
        submit()

    # Assert
    project.refresh_from_db()
    assert project.revision == offer_fields["expected_project_revision"] + 1
    assert not Quote.objects.exists()


def test_quote_first_rejects_homeowner_edit(
    project, post_offer, change_address, installer_account, offer_fields
):
    # Arrange
    original_address = project.street_address

    # Act and Assert
    with transaction.atomic():
        response = post_offer(offer_fields)
        assert response.status_code == HTTPStatus.CREATED
        assert_write_is_blocked(change_address)
    with pytest.raises(ProjectWriteConflict):
        change_address()

    # Assert
    quote = Quote.objects.get(pk=response.json()["id"])
    assert quote.project_id == project.pk
    assert quote.installer_id == installer_account.installer_id
    assert quote.status == response.json()["status"] == "pending"
    project.refresh_from_db()
    assert project.street_address == original_address
    assert project.revision == offer_fields["expected_project_revision"]


def test_same_installer_retains_both_offers_at_same_revision(
    project, installer_account, offer_fields
):
    # Arrange
    first = quote_write(project, installer_account, offer_fields)
    alternative = quote_write(
        project, installer_account, {**offer_fields, "total_price": "14000.00"}
    )

    # Act and Assert
    with transaction.atomic():
        first_offer = first()
        assert_write_is_blocked(alternative)
    second_offer = alternative()

    # Assert
    retained = Quote.objects.filter(
        project=project, installer_id=installer_account.installer_id
    )
    assert list(retained.order_by("pk").values_list("pk", flat=True)) == [
        first_offer["id"],
        second_offer["id"],
    ]
    project.refresh_from_db()
    assert project.revision == offer_fields["expected_project_revision"]
