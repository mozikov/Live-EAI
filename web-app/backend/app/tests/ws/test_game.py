import time
import uuid
from asyncio import TimeoutError
from unittest.mock import Mock

from fastapi.testclient import TestClient
from loguru import logger
from sqlmodel import Session, select

from app.enums.strategy_enum import StrategyEnum
from app.factories.game_config_emotion_factory import GameConfigEmotionFactory
from app.factories.game_config_factory import GameConfigFactory
from app.factories.game_factory import GameFactory
from app.factories.game_strategy_factory import GameStrategyFactory
from app.factories.game_translation_factory import GameTranslationFactory
from app.factories.UserFactory import UserFactory
from app.models.game.game_session_table import GameSession
from app.models.game.game_table import Game
from app.seeders.games_seeder import GamesSeeder
from app.services.agents.agent_openai import AgentOpenaiService
from app.tests.utils.admin_token import get_admin_token_headers
from app.tests.utils.create_admin import create_admin_user


class TestGame:
    """Тестирование игрового процесса.

    Запуск:
        sudo docker compose exec backend pytest /app/app/tests/ws/test_game.py -s

    """

    def test_websocket(
        self,
        client: TestClient,
        session: Session,
        mocker: Mock,
    ) -> None:
        mocker.patch(
            "app.services.ws_connection_manager.WsConnectionManager.wait_for_connections",
            side_effect=TimeoutError("Connection timed out"),
        )

        game_config_factory = GameConfigFactory(session)
        game_config_emotion_factory = GameConfigEmotionFactory(session)

        game_ws_id = "d5997f5d90d8745459bfc771eef34b2e"
        games_seeder = GamesSeeder(
            game_factory=GameFactory(session),
            translation_factory=GameTranslationFactory(session),
            game_strategy_factory=GameStrategyFactory(session),
            game_config_factory=game_config_factory,
            game_config_emotion_factory=game_config_emotion_factory,
        )
        games_seeder.seed()

        game = session.exec(select(Game)).first()
        assert isinstance(game, Game)
        user = create_admin_user(session, "password")

        game_config = game_config_factory.create(game_id=game.id)
        game_config_emotion = game_config_emotion_factory.create(
            game_config_id=game_config.id
        )

        game_session = GameSession(
            id=uuid.uuid4(),
            game_id=game.id,
            game_ws_id=game_ws_id,
            player_a_id=None,
            start_time=None,
            end_time=None,
            config_id=game_config.id,
            emotion_id=game_config_emotion.id,
        )
        session.add(game_session)
        session.commit()

        rounds_limit = game_config.n_steps

        user_factory = UserFactory(session)
        mock_user_repo = Mock()
        mock_user_repo.get_user_by_email.return_value = user_factory.create()

        agent_service = AgentOpenaiService(user_repo=mock_user_repo)
        client.app.dependency_overrides[AgentOpenaiService] = lambda: agent_service  # type: ignore

        headers = get_admin_token_headers(client, user.email, "password")

        logger.info(f"Соединяемся с вебсокетом {game_session.game_ws_id=}")
        with client.websocket_connect(
            f"/api/games/play/{game_session.game_ws_id}/{user.id}"
        ) as websocket:
            data = websocket.receive_json()
            assert "type" in data
            assert data["type"] == "emotion"
            assert "content" in data
            assert isinstance(data["content"], list)

            data = websocket.receive_json()
            assert "type" in data
            assert data["type"] == "avatar"
            assert "content" in data
            assert isinstance(data["content"], str)

            data = websocket.receive_json()
            assert "type" in data
            assert "content" in data
            assert data["type"] == "wait_players"
            assert data["content"] == "Waiting for another player to connect."

            # Проверяем число открытых коннекшенов "снаружи"
            url = client.app.url_path_for("debug_socket_connections")  # type: ignore
            res = client.get(url, headers=headers).json()

            assert f"game_ws_id_{game_ws_id}" in res["active_connections"]
            assert len(res) == 2

            played_rounds = 0
            while True:
                data = websocket.receive_json()
                if data.get("type") == "game_over":
                    assert "content" in data
                    assert "playerA_payoff" in data["content"]
                    assert "playerB_payoff" in data["content"]
                    break

                assert "type" in data
                assert data["type"] == "move"

                websocket.send_json({"strategy": StrategyEnum.DEFECT.value})
                data = websocket.receive_json()
                assert "type" in data
                assert data["type"] == "wait"

                timeout = 5
                start_time = time.time()
                while time.time() - start_time < timeout:
                    data = websocket.receive_json()
                    if data.get("type") == "results":
                        assert "content" in data
                        assert "round_results" in data["content"]
                        assert "playerA_strategy" in data["content"]["round_results"]
                        assert "playerB_strategy" in data["content"]["round_results"]
                        assert "playerA_payoff" in data["content"]["round_results"]
                        assert "playerB_payoff" in data["content"]["round_results"]
                        break
                else:
                    raise AssertionError("results not received")

                played_rounds += 1
                if played_rounds > rounds_limit:
                    raise AssertionError("round limit exceeded")

            assert played_rounds == rounds_limit

        url = client.app.url_path_for("debug_game")  # type: ignore
        response = client.get(url, headers=headers)
        assert response.status_code == 200
        res = response.json()

        assert res[0]["game_ws_id"] == game_ws_id
        assert len(res[0]["rounds"]) == rounds_limit
