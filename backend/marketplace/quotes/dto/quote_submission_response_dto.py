from typing import TypedDict

from marketplace.quotes.models.quote import Quote


class QuoteSubmissionResponseDTO(TypedDict):
    id: int
    project_id: int
    system_size_kw: str
    total_price: str
    panel_manufacturer: str
    panel_count: int
    warranty_years: int
    estimated_annual_production_kwh: str
    message: str
    status: str
    price_per_watt: str


def from_quote(quote: Quote) -> QuoteSubmissionResponseDTO:
    return {
        "id": quote.pk,
        "project_id": quote.project_id,
        "system_size_kw": str(quote.system_size_kw),
        "total_price": format(quote.total_price, ".2f"),
        "panel_manufacturer": quote.panel_manufacturer,
        "panel_count": quote.panel_count,
        "warranty_years": quote.warranty_years,
        "estimated_annual_production_kwh": str(quote.estimated_annual_production_kwh),
        "message": quote.message,
        "status": quote.status,
        "price_per_watt": str(quote.price_per_watt),
    }
