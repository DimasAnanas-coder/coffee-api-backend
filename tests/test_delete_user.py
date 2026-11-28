import pytest

from app.exceptions.user import UserNotFoundError
from app.use_cases.delete_user import DeleteUserUseCase


pytestmark = pytest.mark.unit


def test_delete_user_deletes_existing_user(uow, users):
    assert DeleteUserUseCase(uow).execute(users[-1].id) is None

    assert uow.users.get_all() == users[:-1]


def test_delete_user_raises_when_missing(uow, users):
    with pytest.raises(UserNotFoundError):
        DeleteUserUseCase(uow).execute(2)

    assert uow.users.get_all() == users
