from collections.abc import Iterator

from sqlalchemy import Connection, Engine, create_engine
from sqlalchemy.orm import Session
from sqlalchemy.orm.session import JoinTransactionMode

from ..config import get_settings


def get_engine(test: bool = False) -> Engine:
    settings = get_settings()
    if test:
        test_url = settings.test_database_url
        if test_url is None:
            raise ValueError("Set TEST_DATABASE_URL in .env to open a test session")
        database_url = test_url.get_secret_value()
    else:
        database_url = settings.database_url.get_secret_value()

    return create_engine(database_url)


def get_session(
    test: bool = False,
    *,
    bind: Engine | Connection | None = None,
    join_transaction_mode: JoinTransactionMode = "conditional_savepoint",
) -> Session:
    if bind is None:
        bind = get_engine(test)
    return Session(bind, autoflush=False, join_transaction_mode=join_transaction_mode)


def get_db(test: bool = False) -> Iterator[Session]:
    with get_session(test) as session:
        yield session
