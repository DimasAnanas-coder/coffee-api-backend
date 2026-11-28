from decimal import Decimal

import pytest

from app.exceptions.order import InsufficientBalanceError
from app.exceptions.user import UserNotFoundError
from app.schemas import Order, OrderCreate, OrderStatus, User
from app.use_cases.create_order import CreateOrderUseCase


class FakeUsers:
    def __init__(self, user):
        self.user = user

    def get_by_id_for_update(self, user_id):
        if self.user is None or self.user.id != user_id:
            return None
        return self.user

    def set_balance(self, user_id, balance):
        self.user.balance = balance


class FakeOrders:
    def __init__(self):
        self.orders = []

    def add(self, order_data):
        order = Order(
            id=len(self.orders) + 1,
            user_id=order_data.user_id,
            amount=order_data.amount,
            status=OrderStatus.pending,
        )
        self.orders.append(order)
        return order


class FakeUnitOfWork:
    def __init__(self, user):
        self.users = FakeUsers(user)
        self.orders = FakeOrders()
        self.rolled_back = False

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.rolled_back = exc_type is not None
        return False


@pytest.fixture
def order_uow():
    user = User(
        id=1,
        name=None,
        email="buyer@example.com",
        balance=Decimal("100.00"),
    )
    return FakeUnitOfWork(user)


@pytest.mark.unit
@pytest.mark.parametrize(
    ("amount", "balance_after"),
    [
        ("0.01", Decimal("99.99")),
        ("25.00", Decimal("75.00")),
        ("100.00", Decimal("0.00")),
    ],
)
def test_create_order_saves_order_and_debits_balance(order_uow, amount, balance_after):
    result = CreateOrderUseCase(order_uow).execute(OrderCreate(user_id=1, amount=amount))

    assert result == order_uow.orders.orders[0]
    assert result.id == 1
    assert result.user_id == 1
    assert result.amount == Decimal(amount)
    assert result.status is OrderStatus.pending
    assert order_uow.users.user.balance == balance_after
    assert len(order_uow.orders.orders) == 1
    assert not order_uow.rolled_back


@pytest.mark.unit
@pytest.mark.parametrize("amount", ["0", "-0.01", "-100.00"])
def test_create_order_rejects_non_positive_amount(order_uow, amount):
    order_data = type("OrderInput", (), {"user_id": 1, "amount": Decimal(amount)})()

    with pytest.raises(ValueError, match="положительной"):
        CreateOrderUseCase(order_uow).execute(order_data)

    assert order_uow.users.user.balance == Decimal("100.00")
    assert order_uow.orders.orders == []


@pytest.mark.unit
def test_create_order_rejects_missing_user(order_uow):
    order_uow.users.user = None

    with pytest.raises(UserNotFoundError):
        CreateOrderUseCase(order_uow).execute(OrderCreate(user_id=1, amount="25.00"))

    assert order_uow.orders.orders == []
    assert order_uow.rolled_back


@pytest.mark.unit
@pytest.mark.parametrize("amount", ["100.01", "1000000.00"])
def test_create_order_rejects_amount_over_balance(order_uow, amount):
    with pytest.raises(InsufficientBalanceError):
        CreateOrderUseCase(order_uow).execute(OrderCreate(user_id=1, amount=amount))

    assert order_uow.users.user.balance == Decimal("100.00")
    assert order_uow.orders.orders == []
    assert order_uow.rolled_back
