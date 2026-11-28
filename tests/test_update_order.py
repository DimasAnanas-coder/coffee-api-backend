import pytest

from app.exceptions.order import OrderAlreadyCompletedError, OrderNotFoundError
from app.schemas import OrderStatus, OrderUpdate
from app.use_cases.update_order import UpdateOrderUseCase


pytestmark = pytest.mark.unit


def test_update_order_updates_existing_order(uow, orders):
    result = UpdateOrderUseCase(uow).execute(1, OrderUpdate(status=OrderStatus.ready))

    assert result == orders[0].model_copy(update={"status": OrderStatus.ready})
    assert uow.orders.get_all() == [result, *orders[1:]]


def test_update_order_rejects_completed_order(uow):
    uow.orders.update(1, {"status": OrderStatus.completed})
    existing_orders = uow.orders.get_all()

    with pytest.raises(OrderAlreadyCompletedError):
        UpdateOrderUseCase(uow).execute(1, OrderUpdate(status=OrderStatus.ready))

    assert uow.orders.get_all() == existing_orders


def test_update_order_raises_when_missing(uow, orders):
    with pytest.raises(OrderNotFoundError):
        UpdateOrderUseCase(uow).execute(2, OrderUpdate(status=OrderStatus.ready))

    assert uow.orders.get_all() == orders
