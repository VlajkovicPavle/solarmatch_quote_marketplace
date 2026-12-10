from dataclasses import dataclass
from enum import StrEnum

from marketplace.quotes.models.enums import QuoteStatus


@dataclass(frozen=True)
class QuoteFilters:
    status: QuoteStatus | None
    project_id: int | None
    exclude_status: QuoteStatus | None = None


class QuoteSort(StrEnum):
    TOTAL_PRICE = "total_price"
    PRICE_PER_WATT = "price_per_watt"
    WARRANTY_YEARS = "warranty_years"
