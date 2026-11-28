import pytest

from app.exceptions.user import UserAlreadyExistsError, UserNotFoundError
from app.schemas import UserUpdate
from app.use_cases.update_user import UpdateUserUseCase


pytestmark = pytest.mark.unit


def test_update_user_changes_requested_fields(uow, users):
    user = users[-1]
    update = UserUpdate(name="New name", email=user.email)

    result = UpdateUserUseCase(uow).execute(user.id, update)

    assert result == user.model_copy(update={"name": "New name"})
    assert uow.users.get_all() == [*users[:-1], result]


@pytest.mark.parametrize("repository_size", [4], indirect=True, ids=["four-records"])
def test_update_user_rejects_duplicate_email(uow, users):

    with pytest.raises(UserAlreadyExistsError):
        UpdateUserUseCase(uow).execute(1, UserUpdate(email=users[-1].email))

    assert uow.users.get_all() == users


def test_update_user_raises_when_missing(uow, users):
    with pytest.raises(UserNotFoundError):
        UpdateUserUseCase(uow).execute(2, UserUpdate(name="New name"))

    assert uow.users.get_all() == users
