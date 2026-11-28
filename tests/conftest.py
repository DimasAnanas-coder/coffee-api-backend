from collections.abc import Iterator
from decimal import Decimal

import pytest
from sqlalchemy.orm import Session

from app.infrastructure.database import get_session
from app.schemas import Order, OrderCreate, OrderStatus, User, UserCreate


class FakeUsers:
    def __init__(self, users):
        self._users = {user.id: user.model_copy() for user in users}
        self._next_id = max(self._users, default=0) + 1

    def get_all(self, limit=None, offset=0):
        users = sorted(self._users.values(), key=lambda user: user.id)
        end = None if limit is None else offset + limit
        return users[offset:end]

    def get_by_id(self, user_id):
        return self._users.get(user_id)

    def get_by_id_for_update(self, user_id):
        return self.get_by_id(user_id)

    def get_by_email(self, email):
        return next((user for user in self._users.values() if user.email == email), None)

    def add(self, user_data: UserCreate):
        user = User(id=self._next_id, **user_data.model_dump())
        self._users[user.id] = user
        self._next_id += 1
        return user

    def update(self, user_id, update_data):
        user = self.get_by_id(user_id)
        if user is None:
            return None
        updated_user = user.model_copy(update=update_data)
        self._users[user_id] = updated_user
        return updated_user

    def set_balance(self, user_id, balance):
        self.update(user_id, {"balance": balance})

    def delete(self, user_id):
        return self._users.pop(user_id, None)


class FakeOrders:
    def __init__(self, orders):
        self._orders = {order.id: order.model_copy() for order in orders}
        self._next_id = max(self._orders, default=0) + 1

    def get_all(self, order_status=None, limit=None, offset=0):
        orders = sorted(self._orders.values(), key=lambda order: order.id)
        if order_status is not None:
            orders = [order for order in orders if order.status == order_status]
        end = None if limit is None else offset + limit
        return orders[offset:end]

    def get_by_id(self, order_id):
        return self._orders.get(order_id)

    def add(self, order_data: OrderCreate):
        order = Order(id=self._next_id, status=OrderStatus.pending, **order_data.model_dump())
        self._orders[order.id] = order
        self._next_id += 1
        return order

    def update(self, order_id, update_data):
        order = self.get_by_id(order_id)
        if order is None:
            return None
        updated_order = order.model_copy(update=update_data)
        self._orders[order_id] = updated_order
        return updated_order

    def delete(self, order_id):
        return self._orders.pop(order_id, None)


class FakeUnitOfWork:
    def __init__(self, users, orders):
        self.users = FakeUsers(users)
        self.orders = FakeOrders(orders)
        self.rolled_back = False

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.rolled_back = exc_type is not None
        return False


@pytest.fixture(params=[1, 4], ids=["single-record", "four-records"])
def repository_size(request):
    return request.param


@pytest.fixture
def users(repository_size):
    return [
        User(id=1, name="Ira", email="ira@example.com", balance=Decimal("100.00")),
        User(id=3, name="Anna", email="anna@example.com", balance=Decimal("30.00")),
        User(id=5, name="Ivan", email="ivan@example.com", balance=Decimal("50.00")),
        User(id=8, name="Max", email="max@example.com", balance=Decimal("80.00")),
    ][:repository_size]


@pytest.fixture
def orders(repository_size):
    return [
        Order(id=1, user_id=1, amount=Decimal("25.00"), status=OrderStatus.pending),
        Order(id=3, user_id=3, amount=Decimal("15.00"), status=OrderStatus.ready),
        Order(id=5, user_id=5, amount=Decimal("35.00"), status=OrderStatus.pending),
        Order(id=8, user_id=1, amount=Decimal("45.00"), status=OrderStatus.completed),
    ][:repository_size]


@pytest.fixture
def uow(users, orders):
    return FakeUnitOfWork(users, orders)


@pytest.fixture
def db_session() -> Iterator[Session]:
    with get_session(test=True) as session:
        try:
            yield session
        finally:
            session.rollback()
