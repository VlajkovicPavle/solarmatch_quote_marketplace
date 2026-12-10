from pydantic import Field

from infrastructure.dto.paged_list_request_dto import PagedListRequestDTO
from marketplace.quotes.quote_filters import QuoteSort


class ProjectQuoteListRequestDTO(PagedListRequestDTO[QuoteSort]):
    sort: QuoteSort = Field(default=QuoteSort.TOTAL_PRICE, strict=False)

    def _criterion(self) -> QuoteSort:
        return self.sort
