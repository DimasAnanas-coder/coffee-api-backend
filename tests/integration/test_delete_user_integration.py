import pytest

from app.exceptions.user import UserHasOrdersError
from app.schemas import OrderCreate
from app.use_cases.delete_user import DeleteUserUseCase


pytestmark = pytest.mark.integration


def test_delete_user_rejects_user_with_orders(postgres_uow, buyer):
    with postgres_uow:
        order = postgres_uow.orders.add(OrderCreate(user_id=buyer.id, amount="25.00"))

    with pytest.raises(UserHasOrdersError) as error:
        DeleteUserUseCase(postgres_uow).execute(buyer.id)

    assert error.value.user_id == buyer.id
    with postgres_uow:
        assert postgres_uow.users.get_by_id(buyer.id) == buyer
        assert postgres_uow.orders.get_by_id(order.id) == order
