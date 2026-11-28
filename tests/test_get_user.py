import pytest

from app.exceptions.user import UserNotFoundError
from app.use_cases.get_user import GetUserUseCase


pytestmark = pytest.mark.unit


def test_get_user_returns_user_by_id(uow, users):
    user = users[-1]

    assert GetUserUseCase(uow).execute(user.id) == user


def test_get_user_returns_user_by_email(uow, users):
    user = users[-1]

    assert GetUserUseCase(uow).execute_by_email(user.email) == user


def test_get_user_raises_when_id_is_missing(uow):
    with pytest.raises(UserNotFoundError):
        GetUserUseCase(uow).execute(2)


def test_get_user_raises_when_email_is_missing(uow):
    with pytest.raises(UserNotFoundError):
        GetUserUseCase(uow).execute_by_email("missing@example.com")
