from decimal import Decimal

import pytest
from pydantic import ValidationError

from app.schemas import OrderCreate


@pytest.mark.unit
@pytest.mark.parametrize(
    ("user_id", "amount"),
    [
        (1, "0.01"),
        (2, "1"),
        (3, "25.00"),
        (2**63 - 1, "999999999999999999999999999999.99"),
    ],
)
def test_order_create_accepts_positive_user_id_and_amount(user_id, amount):
    order = OrderCreate(user_id=user_id, amount=amount)

    assert order.user_id == user_id
    assert order.amount == Decimal(amount)


@pytest.mark.unit
@pytest.mark.parametrize("user_id", [0, -1])
def test_order_create_rejects_non_positive_user_id(user_id):
    with pytest.raises(ValidationError):
        OrderCreate(user_id=user_id, amount="25.00")


@pytest.mark.unit
@pytest.mark.parametrize("amount", ["0", "0.00", "-0.01", "-100"])
def test_order_create_rejects_non_positive_amount(amount):
    with pytest.raises(ValidationError):
        OrderCreate(user_id=1, amount=amount)


@pytest.mark.unit
@pytest.mark.parametrize("amount", ["invalid", "NaN", "Infinity", "-Infinity"])
def test_order_create_rejects_invalid_amount(amount):
    with pytest.raises(ValidationError):
        OrderCreate(user_id=1, amount=amount)
