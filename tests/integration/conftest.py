from collections.abc import Iterator
from uuid import uuid4

import pytest
from sqlalchemy import text
from sqlalchemy.orm import Session
from sqlalchemy.schema import CreateSchema

from app.infrastructure.models import Base
from app.infrastructure.unit_of_work import SqlAlchemyUnitOfWork
from app.schemas import User, UserCreate


@pytest.fixture
def postgres_uow(db_session: Session) -> Iterator[SqlAlchemyUnitOfWork]:
    connection = db_session.connection()
    schema_name = f"coffee_test_{uuid4().hex}"
    connection.execute(CreateSchema(schema_name))
    connection.execute(text(f"SET LOCAL search_path TO {schema_name}"))
    Base.metadata.create_all(connection)

    with Session(connection, autoflush=False, join_transaction_mode="create_savepoint") as session:
        yield SqlAlchemyUnitOfWork(session)


@pytest.fixture
def buyer(postgres_uow: SqlAlchemyUnitOfWork) -> User:
    with postgres_uow:
        return postgres_uow.users.add(UserCreate(email="buyer@example.com", balance="100.00"))
