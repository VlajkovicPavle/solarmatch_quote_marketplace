from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, field_validator

OfferDecimal = Annotated[Decimal, Field(strict=False, allow_inf_nan=True)]


class QuoteOfferTermsDTO(BaseModel):
    model_config = ConfigDict(
        strict=True, frozen=True, extra="forbid", hide_input_in_errors=True
    )

    system_size_kw: OfferDecimal
    total_price: OfferDecimal
    panel_manufacturer: str
    panel_count: int
    warranty_years: int
    estimated_annual_production_kwh: OfferDecimal
    message: str = ""

    @field_validator(
        "system_size_kw",
        "total_price",
        "estimated_annual_production_kwh",
        mode="before",
        json_schema_input_type=str,
    )
    @classmethod
    def require_decimal_string(cls, value: object) -> str:
        if not isinstance(value, str):
            raise ValueError("Use a decimal string.")
        return value
