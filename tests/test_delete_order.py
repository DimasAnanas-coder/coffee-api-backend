import pytest

from app.exceptions.order import OrderAlreadyCompletedError, OrderNotFoundError
from app.schemas import OrderStatus
from app.use_cases.delete_order import DeleteOrderUseCase


pytestmark = pytest.mark.unit


def test_delete_order_deletes_existing_order(uow, orders):
    assert DeleteOrderUseCase(uow).execute(1) is None

    assert uow.orders.get_all() == orders[1:]


def test_delete_order_rejects_completed_order(uow):
    uow.orders.update(1, {"status": OrderStatus.completed})
    existing_orders = uow.orders.get_all()

    with pytest.raises(OrderAlreadyCompletedError):
        DeleteOrderUseCase(uow).execute(1)

    assert uow.orders.get_all() == existing_orders


def test_delete_order_raises_when_missing(uow, orders):
    with pytest.raises(OrderNotFoundError):
        DeleteOrderUseCase(uow).execute(2)

    assert uow.orders.get_all() == orders
