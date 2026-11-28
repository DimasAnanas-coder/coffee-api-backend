import pytest
from sqlalchemy import text
from sqlalchemy.orm import Session


@pytest.mark.integration
def test_postgres_connection(db_session: Session):
    assert db_session.scalar(text("SELECT 1")) == 1
