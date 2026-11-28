from decimal import Decimal

import pytest

from app.schemas import OrderCreate


@pytest.mark.unit
def test_order_create_parses_amount():
    order = OrderCreate(user_id=1, amount="25.00")

    assert order.amount == Decimal("25.00")
