import pytest

from app.exceptions.user import UserAlreadyExistsError
from app.schemas import User, UserCreate
from app.use_cases.create_user import CreateUserUseCase


pytestmark = pytest.mark.unit


def test_create_user_adds_user_when_email_is_available(uow, users):
    data = UserCreate(name="New user", email="new@example.com", balance="12.50")

    result = CreateUserUseCase(uow).execute(data)

    assert result == User(id=users[-1].id + 1, **data.model_dump())
    assert uow.users.get_all() == [*users, result]


def test_create_user_rejects_duplicate_email(uow, users):
    with pytest.raises(UserAlreadyExistsError):
        CreateUserUseCase(uow).execute(UserCreate(email=users[-1].email, balance=0))

    assert uow.users.get_all() == users
