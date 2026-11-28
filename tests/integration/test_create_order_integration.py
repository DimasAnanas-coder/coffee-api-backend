from decimal import Decimal

import pytest

from app.exceptions.order import InsufficientBalanceError
from app.schemas import OrderCreate, OrderStatus
from app.use_cases.create_order import CreateOrderUseCase


pytestmark = pytest.mark.integration


def test_create_order_saves_order_and_debits_balance(postgres_uow, buyer):
    order = CreateOrderUseCase(postgres_uow).execute(
        OrderCreate(user_id=buyer.id, amount="25.00")
    )

    with postgres_uow:
        saved_order = postgres_uow.orders.get_by_id(order.id)
        saved_buyer = postgres_uow.users.get_by_id(buyer.id)

    assert saved_order == order
    assert saved_order.user_id == buyer.id
    assert saved_order.amount == Decimal("25.00")
    assert saved_order.status is OrderStatus.pending
    assert saved_buyer.balance == Decimal("75.00")


def test_create_order_rejects_amount_over_balance(postgres_uow, buyer):
    with pytest.raises(InsufficientBalanceError):
        CreateOrderUseCase(postgres_uow).execute(
            OrderCreate(user_id=buyer.id, amount="100.01")
        )

    with postgres_uow:
        assert postgres_uow.orders.get_all() == []
        assert postgres_uow.users.get_by_id(buyer.id) == buyer
