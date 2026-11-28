import pytest

from app.exceptions.order import OrderNotFoundError
from app.use_cases.get_order import GetOrderUseCase


pytestmark = pytest.mark.unit


def test_get_order_returns_order(uow, orders):
    order = orders[-1]

    assert GetOrderUseCase(uow).execute(order.id) == order


def test_get_order_raises_when_missing(uow):
    with pytest.raises(OrderNotFoundError):
        GetOrderUseCase(uow).execute(2)
