from decimal import Decimal, ROUND_HALF_UP


CENT = Decimal("0.01")
MINIMUM_FEE = Decimal("2.00")
FEE_RATE = Decimal("0.03")


def calculate_fee(amount: Decimal) -> Decimal:
    """Return 3% of amount, rounded to cents, with a USD 2.00 minimum."""
    if not isinstance(amount, Decimal):
        amount = Decimal(str(amount))
    if not amount.is_finite():
        raise ValueError("Amount must be a finite number.")
    if amount < Decimal("10.00") or amount > Decimal("1000.00"):
        raise ValueError("Amount must be between USD 10.00 and USD 1,000.00.")
    percentage_fee = (amount * FEE_RATE).quantize(CENT, rounding=ROUND_HALF_UP)
    return max(percentage_fee, MINIMUM_FEE)
