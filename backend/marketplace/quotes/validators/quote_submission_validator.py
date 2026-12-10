from decimal import Decimal

from django.core.exceptions import ValidationError

from marketplace.quotes.dto.quote_offer_terms_dto import QuoteOfferTermsDTO
from marketplace.quotes.price_per_watt import CENT_PLACES


class QuoteSubmissionValidator:
    MIN_SYSTEM_SIZE_KW = Decimal("0.001")
    MAX_SYSTEM_SIZE_KW = Decimal("100")
    MIN_TOTAL_PRICE = Decimal("0.00")
    MAX_TOTAL_PRICE = Decimal("1000000.00")

    @classmethod
    def validate(cls, dto: QuoteOfferTermsDTO) -> None:
        _require_decimal_range(
            "system_size_kw",
            dto.system_size_kw,
            cls.MIN_SYSTEM_SIZE_KW,
            cls.MAX_SYSTEM_SIZE_KW,
        )
        _require_positive_decimal(
            "estimated_annual_production_kwh", dto.estimated_annual_production_kwh
        )
        _require_decimal_range(
            "total_price", dto.total_price, cls.MIN_TOTAL_PRICE, cls.MAX_TOTAL_PRICE
        )
        _require_whole_cents(dto.total_price)
        if not dto.panel_manufacturer.strip():
            raise ValidationError({"panel_manufacturer": "Specify a manufacturer."})
        if dto.panel_count <= 0:
            raise ValidationError({"panel_count": "Use a positive panel count."})
        if dto.warranty_years < 0:
            raise ValidationError({"warranty_years": "Use nonnegative warranty years."})


def _require_positive_decimal(field: str, value: Decimal) -> None:
    if not value.is_finite() or value <= 0:
        raise ValidationError({field: "Use a finite positive value."})


def _require_decimal_range(
    field: str, value: Decimal, minimum: Decimal, maximum: Decimal
) -> None:
    if not value.is_finite() or not minimum <= value <= maximum:
        raise ValidationError(
            {field: f"Use a finite value from {minimum} to {maximum}."}
        )


def _require_whole_cents(price: Decimal) -> None:
    _, digits, exponent = price.as_tuple()
    if exponent < -CENT_PLACES and any(digits[exponent + CENT_PLACES :]):
        raise ValidationError({"total_price": "Use whole cents."})
