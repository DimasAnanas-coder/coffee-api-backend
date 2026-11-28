from collections.abc import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from ..config import get_settings

def get_session(test: bool = False) -> Session:
    settings = get_settings()
    if test:
        test_url = settings.test_database_url
        if test_url is None:
            raise ValueError("Set TEST_DATABASE_URL in .env to open a test session")
        database_url = test_url.get_secret_value()
    else:
        database_url = settings.database_url.get_secret_value()

    engine = create_engine(database_url)
    return Session(engine, autoflush=False)


def get_db(test: bool = False) -> Iterator[Session]:
    with get_session(test) as session:
        yield session
