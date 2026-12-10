import pytest
from django.core.exceptions import ValidationError

from marketplace.quotes.dto.quote_submission_dto import QuoteSubmissionDTO
from marketplace.quotes.validators.quote_submission_validator import (
    QuoteSubmissionValidator,
)


def test_accepts_free_offer(offer_fields):
    # Arrange
    offer = QuoteSubmissionDTO.model_validate({**offer_fields, "total_price": "0.00"})

    # Act
    result = QuoteSubmissionValidator.validate(offer)

    # Assert
    assert result is None


@pytest.mark.parametrize("price", ["-0.01", "12.345"], ids=["negative", "partial-cent"])
def test_rejects_invalid_price(offer_fields, price):
    # Arrange
    offer = QuoteSubmissionDTO.model_validate({**offer_fields, "total_price": price})

    # Act and Assert
    with pytest.raises(ValidationError) as error:
        QuoteSubmissionValidator.validate(offer)
    assert "total_price" in error.value.message_dict
