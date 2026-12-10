from decimal import Decimal
from fractions import Fraction
from math import floor

WATTS_PER_KILOWATT = 1_000
CENT_PLACES = 2
CENTS_PER_DOLLAR = 10**CENT_PLACES


def calculate_price_per_watt(total_price: Decimal, system_size_kw: Decimal) -> Decimal:
    system_size_watts = Fraction(system_size_kw) * WATTS_PER_KILOWATT
    price_per_watt = Fraction(total_price) / system_size_watts
    cents_per_watt = price_per_watt * CENTS_PER_DOLLAR
    whole_cents = floor(cents_per_watt + Fraction(1, 2))
    return Decimal((0, Decimal(whole_cents).as_tuple().digits, -CENT_PLACES))
