from decimal import Decimal
import pytest
from app.services import calculate_fee


@pytest.mark.parametrize(("amount", "expected"), [
    ("10.00", "2.00"),
    ("50.00", "2.00"),
    ("66.67", "2.00"),
    ("100.00", "3.00"),
    ("1000.00", "30.00"),
    ("99.99", "3.00"),
    ("10.01", "2.00"),
])
def test_fee_examples_and_rounding(amount, expected):
    assert calculate_fee(Decimal(amount)) == Decimal(expected)


@pytest.mark.parametrize("amount", [Decimal("9.99"), Decimal("1000.01"), Decimal("-1.00")])
def test_fee_rejects_out_of_range_amount(amount):
    with pytest.raises(ValueError):
        calculate_fee(amount)
