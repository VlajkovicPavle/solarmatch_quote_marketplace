from decimal import Decimal

import pytest

from marketplace.quotes.price_per_watt import calculate_price_per_watt


@pytest.mark.parametrize(
    ("price", "size_kw", "expected"),
    [
        pytest.param("21000", "7.5", "2.80", id="quoted-system"),
        pytest.param("0", "7.5", "0.00", id="free-offer"),
        pytest.param(
            "1005",
            "1.000000000000000000000000000000001",
            "1.00",
            id="just-below-half-cent",
        ),
        pytest.param("1005", "1", "1.01", id="exact-half-cent"),
        pytest.param("1005.01", "1", "1.01", id="above-half-cent"),
    ],
)
def test_price_per_watt_rounds_to_cents(price, size_kw, expected):
    # Arrange
    total_price = Decimal(price)
    system_size_kw = Decimal(size_kw)

    # Act
    result = calculate_price_per_watt(total_price, system_size_kw)

    # Assert
    assert result == Decimal(expected)
    assert result.as_tuple().exponent == -2
