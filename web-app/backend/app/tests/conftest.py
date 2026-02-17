import os
from collections.abc import Generator
from typing import Any
from unittest.mock import MagicMock, Mock, patch

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import MetaData, text
from sqlmodel import Session, create_engine

from app.enums.env_enum import EnvEnum
from app.infrastructure.config import settings
from app.infrastructure.db import get_db
from app.infrastructure.depends import get_mail_service
from app.main import app
from app.services.agents.agent_openai import AgentOpenaiService


@pytest.fixture(scope="session")
def engine() -> Any:
    """
    Creates a SQLAlchemy Engine instance connected to the test database.

    This fixture is scoped at the 'session' level, meaning it is created once per test session.
    The engine is configured using the `SQLALCHEMY_TEST_DATABASE_URI` from the application settings.

    Returns:
    - engine: The SQLAlchemy Engine instance connected to the test database.
    """
    engine = create_engine(str(settings.SQLALCHEMY_TEST_DATABASE_URI))
    return engine


@pytest.fixture(scope="function")
def setup_database(engine: Any) -> Any:
    """
    Sets up the database for each test by dropping all tables and applying migrations.

    This fixture is scoped at the 'function' level, meaning it runs before each test function.
    It uses Alembic to apply migrations to the test database, ensuring the schema is up to date.
    Before applying migrations, it drops all existing tables to guarantee a clean state.

    Args:
    - engine: The SQLAlchemy Engine instance connected to the test database.

    Yields:
    - None: This fixture doesn't return anything but is used to perform setup actions.
    """
    alembic_cfg = Config("alembic.ini")
    alembic_cfg.set_main_option("sqlalchemy.url", str(engine.url))

    meta = MetaData()
    meta.reflect(engine)
    meta.drop_all(engine)

    command.upgrade(alembic_cfg, "head")

    yield


@pytest.fixture(scope="function")
def session(
    engine: Any,
    setup_database: Any,  # noqa: ARG001
) -> Generator[Session, None, None]:
    """
    Provides a SQLAlchemy session for each test function.

    This fixture is scoped at the 'function' level, meaning it is created for each test function.
    It depends on the `setup_database` fixture to ensure that the database is in a clean state
    and all migrations have been applied before creating the session.

    Args:
    - engine: The SQLAlchemy Engine instance connected to the test database.
    - setup_database: Fixture that prepares the database by applying migrations.

    Yields:
    - session: A SQLAlchemy Session instance connected to the test database.
    """
    with Session(engine) as session:
        yield session


@pytest.fixture
def client() -> TestClient:
    """
    Provides a TestClient instance for testing FastAPI endpoints.

    This fixture creates an instance of `TestClient` that is used to simulate requests
    to the FastAPI application during testing. The fixture is created for each test
    function that requires it.

    Returns:
    - client: An instance of `TestClient` for testing FastAPI endpoints.
    """
    return TestClient(app)


@pytest.fixture(scope="session", autouse=True)
def override_test_env() -> Any:
    os.environ["ENVIRONMENT"] = EnvEnum.TESTING.value
    yield
    del os.environ["ENVIRONMENT"]


def override_get_db() -> Generator[Session, None, None]:
    engine = create_engine(str(settings.SQLALCHEMY_TEST_DATABASE_URI))
    with Session(engine) as session:
        yield session


@pytest.fixture(scope="class")
def migrations_clean_up(engine: Any) -> None:
    """Фикстура для тестирования миграций.

    Главное отличие от session фикстуры - нет conn.run_sync(meta.create_all).

    Args:
        engine: AsyncEngine
    """
    with engine.begin() as conn:
        conn.execute(text("DROP SCHEMA IF EXISTS public CASCADE;"))
        conn.execute(text("CREATE SCHEMA IF NOT EXISTS public;"))


@pytest.fixture
def mock_agent_service() -> Mock:
    return Mock(spec=AgentOpenaiService)


@pytest.fixture
def mock_wait_for_connections() -> Generator[Any, Any, Any]:
    with patch(
        "app.services.ws_connection_manager.WsConnectionManager.wait_for_connections",
        side_effect=TimeoutError("Connection timed out"),
    ) as mock:
        yield mock


app.dependency_overrides[get_db] = override_get_db
app.dependency_overrides[get_mail_service] = lambda: MagicMock()
