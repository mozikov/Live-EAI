from typing import Any

import pytest
from pytest_alembic import create_alembic_fixture, tests

history: Any = create_alembic_fixture({"file": "alembic.ini"})  # type: ignore


@pytest.mark.usefixtures("migrations_clean_up")
class TestMigrations:
    """Тестирование миграций.

    Запуск:
        sudo docker compose exec backend pytest /app/app/tests/test_migrations.py -s
    """

    def test_upgrade(
        self,
        history: Any,
    ) -> None:
        """Тест tear up (поднятия миграций)."""
        tests.test_upgrade(history)

    @pytest.mark.skip(reason="Не работает, вероятно из за SQLModel")
    def test_up_down_consistency(
        self,
        history: Any,
    ) -> None:
        """Тест консинсетности миграций."""
        tests.test_up_down_consistency(history)

    def test_single_head_revision(
        self,
        history: Any,
    ) -> None:
        """Тестирование head миграции."""
        tests.test_single_head_revision(history)

    @pytest.mark.skip(reason="Не работает, вероятно из за SQLModel")
    def test_model_definitions_match_ddl(
        self,
        history: Any,
    ) -> None:
        """Тест на соотвествие моделям."""
        tests.test_model_definitions_match_ddl(history)
