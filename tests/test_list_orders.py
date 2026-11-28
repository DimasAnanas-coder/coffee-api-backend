import pytest

from app.schemas import OrderStatus
from app.use_cases.list_orders import ListOrdersUseCase


pytestmark = pytest.mark.unit


def test_list_orders_returns_all_orders(uow, orders):
    assert ListOrdersUseCase(uow).execute() == orders


def test_list_orders_filters_by_status(uow, orders):
    result = ListOrdersUseCase(uow).execute(OrderStatus.pending)

    assert result == [order for order in orders if order.id in (1, 5)]


def test_list_orders_limits_filtered_orders(uow, orders):
    assert ListOrdersUseCase(uow).execute(OrderStatus.pending, limit=1) == orders[:1]


def test_list_orders_paginates_filtered_orders(uow, orders):
    result = ListOrdersUseCase(uow).execute(OrderStatus.pending, limit=1, offset=1)

    assert result == orders[2:3]


def test_list_orders_returns_empty_page_after_last_order(uow, orders):
    assert ListOrdersUseCase(uow).execute(offset=len(orders)) == []
