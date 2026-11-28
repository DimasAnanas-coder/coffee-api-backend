from decimal import Decimal

import pytest

from app.exceptions.order import InsufficientBalanceError
from app.exceptions.user import UserNotFoundError
from app.schemas import Order, OrderCreate, OrderStatus
from app.use_cases.create_order import CreateOrderUseCase


pytestmark = pytest.mark.unit


@pytest.mark.parametrize(
    ("amount", "balance_after"),
    [
        ("0.01", Decimal("99.99")),
        ("25.00", Decimal("75.00")),
        ("100.00", Decimal("0.00")),
    ],
)
def test_create_order_saves_order_and_debits_balance(uow, users, orders, amount, balance_after):
    result = CreateOrderUseCase(uow).execute(OrderCreate(user_id=1, amount=amount))

    assert result == Order(
        id=orders[-1].id + 1,
        user_id=1,
        amount=Decimal(amount),
        status=OrderStatus.pending,
    )
    assert uow.orders.get_all() == [*orders, result]
    buyer_after_order = users[0].model_copy(update={"balance": balance_after})
    assert uow.users.get_all() == [buyer_after_order, *users[1:]]
    assert not uow.rolled_back


@pytest.mark.parametrize("amount", ["0", "-0.01", "-100.00"])
def test_create_order_rejects_non_positive_amount(uow, users, orders, amount):
    order_data = OrderCreate.model_construct(user_id=1, amount=Decimal(amount))

    with pytest.raises(ValueError, match="положительной"):
        CreateOrderUseCase(uow).execute(order_data)

    assert uow.users.get_all() == users
    assert uow.orders.get_all() == orders


def test_create_order_rejects_missing_user(uow, users, orders):
    with pytest.raises(UserNotFoundError):
        CreateOrderUseCase(uow).execute(OrderCreate(user_id=2, amount="25.00"))

    assert uow.users.get_all() == users
    assert uow.orders.get_all() == orders
    assert uow.rolled_back


@pytest.mark.parametrize("amount", ["100.01", "1000000.00"])
def test_create_order_rejects_amount_over_balance(uow, users, orders, amount):
    with pytest.raises(InsufficientBalanceError):
        CreateOrderUseCase(uow).execute(OrderCreate(user_id=1, amount=amount))

    assert uow.users.get_all() == users
    assert uow.orders.get_all() == orders
    assert uow.rolled_back
