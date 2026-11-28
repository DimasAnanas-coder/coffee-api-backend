from collections.abc import Iterator

import pytest
from sqlalchemy.orm import Session

from app.infrastructure.database import get_session


@pytest.fixture
def db_session() -> Iterator[Session]:
    with get_session(test=True) as session:
        try:
            yield session
        finally:
            session.rollback()
