from typing import TypedDict

from marketplace.quotes.dto.quote_submission_response_dto import (
    QuoteSubmissionResponseDTO,
    from_quote,
)
from marketplace.quotes.models.quote import Quote


class QuoteComparisonItemDTO(QuoteSubmissionResponseDTO):
    revision: int


def comparison_item(quote: Quote) -> QuoteComparisonItemDTO:
    return {**from_quote(quote), "revision": quote.revision}


class QuoteListResponseDTO[T: QuoteSubmissionResponseDTO](TypedDict):
    items: tuple[T, ...]
    page: int
    size: int
    next_page: int | None
