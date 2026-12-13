import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from sqlalchemy.orm import sessionmaker

from config import settings


@pytest.fixture(scope="session")
def test_engine():
    if not settings.test_database_url:
        pytest.fail("TEST_DATABASE_URL is not configured")

    test_url = make_url(settings.test_database_url)
    development_url = make_url(settings.database_url)

    if test_url.database != "growthapi_test_db":
        pytest.fail("Tests must use 'growthapi_test_db' database.")

    if test_url.database == development_url.database:
        pytest.fail("Test and development databases must be different.")

    engine = create_engine(settings.test_database_url, echo=False)

    try:
        with engine.connect() as connection:
            actual_database = connection.execute(
                text("SELECT current_database()")
            ).scalar_one()

        if actual_database != "growthapi_test_db":
            pytest.fail("Connected to an unexpected database")

        yield engine
    finally:
        engine.dispose()


@pytest.fixture
def db_session(test_engine):
    connection = test_engine.connect()
    transaction = connection.begin()

    test_session_local = sessionmaker(
        bind=connection,
        join_transaction_mode="create_savepoint",
        autoflush=False,
        expire_on_commit=False,
    )
    session = test_session_local()

    try:
        yield session
    finally:
        try:
            session.close()
        finally:
            try:
                if transaction.is_active:
                    transaction.rollback()
            finally:
                connection.close()
