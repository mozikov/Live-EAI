from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session

from app.enums.games_enum import GamesEnum
from app.factories.game_factory import GameFactory
from app.factories.game_translation_factory import GameTranslationFactory
from app.services.game_manager import GameManager
from app.tests.utils.admin_token import get_admin_token_headers
from app.tests.utils.create_admin import create_admin_user


class TestGameRoutes:
    """Тестирование процесса игры.

    Запуск:
        sudo docker compose exec backend pytest /app/app/tests/routes/test_game.py -s

    """

    def test_available_games(self, client: TestClient, session: Session) -> None:
        game_factory = GameFactory(session=session)

        game1 = game_factory.create(name=GamesEnum.PRISONER)
        game_translation1 = GameTranslationFactory(session=session).create(
            game_id=game1.id, language="en", title="Game 1", description="Description 1"
        )

        game2 = game_factory.create(name=GamesEnum.BOS)
        game_translation2 = GameTranslationFactory(session=session).create(
            game_id=game2.id, language="en", title="Game 2", description="Description 2"
        )

        admin = create_admin_user(session, "password")
        headers = get_admin_token_headers(client, admin.email, "password")
        url = client.app.url_path_for("available_games")  # type: ignore

        response = client.get(url, headers=headers)

        assert response.status_code == 200
        result = response.json()
        assert "data" in result
        assert len(result["data"]) == 2
        titles = [item["title"] for item in result["data"]]
        descriptions = [item["description"] for item in result["data"]]
        assert game_translation1.title in titles
        assert game_translation2.description in descriptions

    @pytest.fixture
    def mock_game_manager(self) -> Mock:
        game_manager = Mock(spec=GameManager)
        game_session_id = "a6ee2c963e8181a21edd5dd5ae73af1e"
        game_manager.find_game.return_value = game_session_id
        return game_manager

    def test_find_game(
        self, client: TestClient, session: Session, mock_game_manager: Mock
    ) -> None:
        game_factory = GameFactory(session=session)
        admin = create_admin_user(session, "password")
        game = game_factory.create(name=GamesEnum.PRISONER)

        headers = get_admin_token_headers(client, admin.email, "password")
        client.app.dependency_overrides[GameManager] = lambda: mock_game_manager  # type: ignore

        url = client.app.url_path_for("find_game", game=game.name.value)  # type: ignore
        response = client.get(url, headers=headers)
        # очищаем подмену, т.к. влияет на другие тесты
        client.app.dependency_overrides.pop(GameManager, None)  # type: ignore

        assert response.status_code == 200
        assert response.json() == "a6ee2c963e8181a21edd5dd5ae73af1e"

    def test_find_game_invalid_game(self, client: TestClient, session: Session) -> None:
        admin = create_admin_user(session, "password")
        headers = get_admin_token_headers(client, admin.email, "password")

        url = client.app.url_path_for("find_game", game="123")  # type: ignore
        response = client.get(url, headers=headers)

        assert response.status_code == 422
        result = response.json()
        assert "detail" in result

    def test_available_games_unauthorized(self, client: TestClient) -> None:
        url = client.app.url_path_for("available_games")  # type: ignore
        response = client.get(url)

        assert response.status_code == 401

    def test_find_game_unauthorized(self, client: TestClient) -> None:
        url = client.app.url_path_for("find_game", game=GamesEnum.PRISONER)  # type: ignore
        response = client.get(url)

        assert response.status_code == 401
