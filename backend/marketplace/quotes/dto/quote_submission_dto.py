from pydantic import Field

from marketplace.projects.project_constraints import MIN_PROJECT_REVISION
from marketplace.quotes.dto.quote_offer_terms_dto import QuoteOfferTermsDTO


class QuoteSubmissionDTO(QuoteOfferTermsDTO):
    expected_project_revision: int = Field(ge=MIN_PROJECT_REVISION)
