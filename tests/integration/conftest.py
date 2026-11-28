import pytest
from sqlalchemy.orm import Session

from app.infrastructure.unit_of_work import SqlAlchemyUnitOfWork
from app.schemas import User, UserCreate


@pytest.fixture
def postgres_uow(db_session: Session) -> SqlAlchemyUnitOfWork:
    return SqlAlchemyUnitOfWork(db_session)


@pytest.fixture
def buyer(postgres_uow: SqlAlchemyUnitOfWork) -> User:
    with postgres_uow:
        return postgres_uow.users.add(UserCreate(email="buyer@example.com", balance="100.00"))
