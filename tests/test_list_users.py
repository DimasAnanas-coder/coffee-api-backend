import pytest

from app.use_cases.list_users import ListUsersUseCase


pytestmark = pytest.mark.unit


def test_list_users_returns_all_users(uow, users):
    assert ListUsersUseCase(uow).execute() == users


def test_list_users_returns_requested_page(uow, users):
    assert ListUsersUseCase(uow).execute(limit=2, offset=1) == users[1:3]


def test_list_users_returns_empty_page_after_last_user(uow, users):
    assert ListUsersUseCase(uow).execute(offset=len(users)) == []
