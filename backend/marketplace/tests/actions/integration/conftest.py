import pytest

from marketplace.models import Quote
from marketplace.quotes.dto.quote_submission_dto import QuoteSubmissionDTO
from marketplace.quotes.quotes_service import create_quote
from users.models import HomeownerUser, InstallerUser


@pytest.fixture
def owned_project(create_project):
    return create_project(HomeownerUser.objects.create())


@pytest.fixture
def submit_offer(offer_fields):
    installer = InstallerUser.objects.create()
    dto = QuoteSubmissionDTO.model_validate(offer_fields)

    def submit(project):
        submitted = create_quote(installer.pk, project.pk, dto)
        return Quote.objects.get(pk=submitted["id"])

    return submit
