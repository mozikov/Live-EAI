import asyncio
import hashlib
import random
import time
import uuid
from datetime import datetime
from typing import TYPE_CHECKING, Any, Final

from fastapi import Depends, WebSocket, WebSocketDisconnect
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session

from app.enums.avatar_type import AvatarType
from app.enums.emotion_content import EmotionContent
from app.enums.games_enum import GamesEnum
from app.enums.opponent_type import OpponentType
from app.enums.strategy_enum import StrategyEnum
from app.infrastructure.db import (
    get_db,
    get_game_repository,
    get_game_session_repository,
    get_user_repository,
)
from app.infrastructure.depends import get_game_config_service
from app.infrastructure.logging_config import logger
from app.infrastructure.redis_client import get_redis
from app.models.game.game_config_emotion_table import GameConfigEmotion
from app.models.game.game_config_table import GameConfig
from app.models.game.game_round_table import GameRound
from app.models.game.game_session_table import GameSession
from app.models.game.game_table import Game
from app.models.game_strategy.game_strategy_table import GameStrategy
from app.models.user.user_table import User
from app.repositories.game_repository import GameRepository
from app.repositories.game_session_repository import GameSessionRepository
from app.repositories.user_repository import UserRepository
from app.services.translation_manager import TranslationManager

from .games.game_config_service import GameConfigService

if TYPE_CHECKING:
    from app.services.agents.agent import AgentServiceAbstract


class GameManager:
    GAMES_QUEUE: Final[str] = "waiting_player"

    def __init__(
        self,
        game_repo: GameRepository = Depends(get_game_repository),
        game_session_repo: GameSessionRepository = Depends(get_game_session_repository),
        session: Session = Depends(get_db),
        user_repo: UserRepository = Depends(get_user_repository),
        game_config_service: GameConfigService = Depends(get_game_config_service),
    ):
        self.game_session: GameSession | None = None
        self.current_user: User | None = None
        self.current_round: GameRound | None = None
        self.max_rounds: int = 3
        self.check_emotions: bool = False
        self.demonstrate_emotions: bool = False
        self.agent: "AgentServiceAbstract" | None = None
        self.game_started: bool = False
        self.game_history: list[Any] = []
        self.total_score_player_a: int = 0
        self.total_score_player_b: int = 0
        self.game_repo = game_repo
        self.game_session_repo = game_session_repo
        self.user_repo = user_repo
        self.game_config_service = game_config_service
        self.emotion_name: str = ""
        self.emotion_reason: str = ""
        self._avatar_url: str = ""

        if session is None:
            logger.error("Method: __init__. Error: No session provided")
            raise RuntimeError("No session provided.")

        self.session = session
        self.tm = TranslationManager()

    @property
    def need_imitate_human(self) -> bool:
        return self.game_config_service.need_imitate_human

    @property
    def opponent_type(self) -> OpponentType:
        return self.game_config_service.opponent_type

    @property
    def player_wait_timeout(self) -> int:
        return self.game_config_service.player_wait_timeout

    @property
    def player_wait_timeout_long(self) -> int:
        return self.game_config_service.player_wait_timeout_long

    @property
    def ai_wait_timeout_from(self) -> int:
        return self.game_config_service.ai_wait_timeout_from

    @property
    def ai_wait_timeout_to(self) -> int:
        return self.game_config_service.ai_wait_timeout_to

    @property
    def avatar_type(self) -> AvatarType:
        return self.game_config_service.avatar_type

    @property
    def avatar_url(self) -> str:
        return self._avatar_url

    @avatar_url.setter
    def avatar_url(self, avatar_url: str) -> None:
        self._avatar_url = avatar_url

    def find_game(self, user: User, selected_game: GamesEnum) -> str:
        """
        Ищет игру для пользователя. Если выбран AI или ИМИТИРОВАТЬ ЧЕЛОВЕКА, сразу создаёт сессию

        Args:
            user: игрок, ищущий игру
            selected_game: выбранная игра

        Returns:
            str: game_ws_id созданной или найденной игровой сессии
        """
        game = self.get_game(selected_game)
        self.game_config_service.game = game

        logger.info(
            f"Find game with opponent: {self.opponent_type.value}. "
            f"NEED_IMITATE_HUMAN: {self.need_imitate_human}"
        )

        if self.opponent_type == OpponentType.AI or self.need_imitate_human:
            logger.info(
                f"AI opponent selected. Creating game session for user: {user.id}."
            )
            self.game_session = self.create_game_session(
                current_user=user,
                selected_game=selected_game,
                game_config=self.game_config_service.game_config,
                game_config_emotionig=self.game_config_service.game_config_emotionig,
            )

            return self.game_session.game_ws_id  # type: ignore

        game_ws_id = self.find_pair(selected_game)
        logger.info(f"Finding game. User: {user.id}. game_ws_id: {game_ws_id}")

        if not game_ws_id:
            self.game_session = self.create_game_session(
                current_user=user,
                selected_game=selected_game,
                game_config=self.game_config_service.game_config,
                game_config_emotionig=self.game_config_service.game_config_emotionig,
            )
            self.enqueue(self.game_session.game_ws_id, selected_game)  # type: ignore
        else:
            self.game_session = self._get_game_session(game_ws_id)

        return self.game_session.game_ws_id  # type: ignore

    def find_pair(self, game: GamesEnum) -> str | None:
        with get_redis() as redis_client:
            try:
                token = redis_client.rpop(game.value)
            except (ValueError, AttributeError) as exc:
                raise RuntimeError("Redis connection error") from exc

            if isinstance(token, bytes):
                return token.decode("utf-8")

            if isinstance(token, str):
                return token

            return None

    def enqueue(self, game_ws_id: str, game: GamesEnum) -> None:
        with get_redis() as redis_client:
            try:
                redis_enqueue = redis_client.lpush(game.value, game_ws_id)
            except (ValueError, AttributeError) as exc:
                raise RuntimeError("Redis connection error") from exc
            logger.info(
                f"Enqueue game. Game: {game_ws_id}. redis enqueue: {redis_enqueue}"
            )

    def create_game_session(
        self,
        current_user: User,
        selected_game: GamesEnum,
        game_config: GameConfig,
        game_config_emotionig: GameConfigEmotion,
    ) -> GameSession:
        game = self.get_game(selected_game)
        hash_str = str(current_user.id) + str(time.time())
        game_ws_id = hashlib.md5(hash_str.encode("utf-8")).hexdigest()

        game_session = GameSession(
            id=uuid.uuid4(),
            game_id=game.id,
            game_ws_id=game_ws_id,
            start_time=None,
            end_time=None,
            config_id=game_config.id,
            emotion_id=game_config_emotionig.id,
        )

        self.session.add(game_session)
        self.session.commit()

        logger.info(
            f"Created game session. User: {current_user.id}. "
            f"Game session: {game_session.id}. "
            f" game_ws_id: {game_ws_id}."
            f" game_config: {game_config.id}."
            f" game_config_emotionig: {game_config_emotionig.id}."
        )

        return game_session

    def get_game(self, selected_game: GamesEnum) -> Game:
        game = self.game_repo.get_by_name(selected_game)

        if game is None:
            logger.error("Method: get_game. Error: The Game not found")
            raise RuntimeError(self.tm._("Game not found."))

        return game

    def _get_game_session(self, token: str) -> GameSession:
        game_session = self.game_session_repo.get_by_token(token)
        if game_session is None:
            logger.error(
                f"Method: get_game_session. Error: The game session with token {token} not found"
            )
            raise RuntimeError(self.tm._("Game not found."))
        logger.info(f"Found game session. Game_session: {game_session.id}")

        return game_session

    def init_game_session(self, token: str, user_id: uuid.UUID) -> None:
        game_session = self._get_game_session(token)
        if game_session.start_time:
            logger.error(
                f"Method: init_game_session. Error: The game session is already started. token {token} . user {str(user_id)}"
            )
            raise RuntimeError("The game session is already started")
        self.game_session = game_session
        self._set_user(user_id)

        self.game_config_service.init_from_game_session(self.game_session)
        self.max_rounds = self.game_config_service.number_of_rounds
        self.check_emotions = self.game_config_service.need_check_emotions
        self.demonstrate_emotions = self.game_config_service.need_demonstrate_emotions
        self.emotion_reason = self.game_config_service.emotion_reason

        user = self.get_user()
        match user.id:
            case self.game_session.player_a_id:
                self.emotion_name = self.game_config_service.emotion_a
            case self.game_session.player_b_id:
                self.emotion_name = self.game_config_service.emotion_b
            case _:
                logger.error(
                    f"Current user {user.id} is not part of the game session. "
                    f"player_a_id: {self.game_session.player_a_id} "
                    f"player_b_id: {self.game_session.player_b_id}"
                )
                raise ValueError(
                    self.tm._("The current user is not participating in a game session")
                )
        logger.info(
            f"initiated game session with token: {token}, for user: {str(user_id)}"
            f" max_rounds: {self.max_rounds}"
            f" check_emotions: {self.check_emotions}"
            f" demonstrate_emotions: {self.demonstrate_emotions}"
            f" emotion_reason: {self.emotion_reason}"
            f" emotion_name: {self.emotion_name}"
        )

    def add_user_to_game_session(self) -> None:
        if self.game_session is None:
            logger.error(
                "Method: add_user_to_game_session. Error: Game session not initialized"
            )
            raise RuntimeError(self.tm._("The game is not initialized"))

        if self.current_user is None:
            logger.error(
                "Method: add_user_to_game_session. Error: User not initialized"
            )
            raise RuntimeError(self.tm._("The game is not initialized"))

        self.game_session_repo.refresh_game_session_object(self.game_session)

        if (
            self.game_session.player_a_id == self.current_user.id
            or self.game_session.player_b_id == self.current_user.id
        ):
            logger.error(
                f"Error: The user {self.current_user.id} already in the game session {self.game_session.id}"
            )
            raise RuntimeError(self.tm._("The user is already in a game session."))

        match (self.game_session.player_a_id, self.game_session.player_b_id):
            case (None, _):  # player_a_id is None
                self.game_session.player_a_id = self.current_user.id
                logger.info(
                    f"user {self.current_user.id} added to the game session {self.game_session.id} as player_a_id"
                )
            case (_, None):  # player_b_id is None
                self.game_session.player_b_id = self.current_user.id
                logger.info(
                    f"user {self.current_user.id} added to the game session {self.game_session.id} as player_b_id"
                )
            case (_, _):  # Both are not None
                logger.error(
                    f"Error: The game session is full {self.game_session.id}. User {self.current_user.id}"
                )
                raise RuntimeError(self.tm._("The game session is full"))

        self.session.add(self.game_session)
        self.session.commit()

    def _set_user(self, user_id: uuid.UUID) -> None:
        user = self.user_repo.get_by_id(user_id)

        if user is None:
            logger.error("Method: set_user. Error: The User not found")
            raise RuntimeError("The User not found")

        if self.game_session is None:
            logger.error("Method: set_user. Error: Game session not initialized")
            raise RuntimeError(self.tm._("The game is not initialized"))

        self.current_user = user
        self.add_user_to_game_session()

    def get_user(self) -> User:
        if self.current_user is None:
            logger.error("Method: get_user. Error: Game session not initialized")
            raise RuntimeError(self.tm._("The game is not initialized"))

        return self.current_user

    def set_agent(self, agent: "AgentServiceAbstract") -> None:
        if self.game_session is None:
            logger.error("Method: set_agent. Error: Game session not initialized")
            raise RuntimeError(self.tm._("The game is not initialized"))

        self.agent = agent
        self.game_session.player_b_id = agent.get_id()
        self.current_user = agent.agent_user
        self.session.add(self.game_session)
        self.session.commit()

        with get_redis() as redis_client:
            redis_client.lrem(
                self.game_session.game.name.value,
                1,
                self.game_session.game_ws_id,  # type: ignore [arg-type]
            )

    def get_current_round(self) -> GameRound:
        self.check_started_game()
        current_round = self.game_session_repo.get_last_game_session_round(
            self.game_session.id  # type: ignore
        )

        if current_round and self._is_round_continue(current_round):
            self.current_round = current_round
            logger.info(
                f"Current round continue. Number: {self.current_round}. Game session: {self.game_session.id}"  # type: ignore
            )
            return self.current_round

        self.current_round = self.create_round(
            1 if current_round is None else current_round.round_number + 1
        )
        logger.info(
            f"Current round created. Number: {self.current_round}. Game session: {self.game_session.id}"  # type: ignore
        )
        return self.current_round

    def create_round(self, round_number: int) -> GameRound:
        self.check_started_game()
        self.game_session_repo.refresh_game_session_object(self.game_session)  # type: ignore

        round = GameRound(round_number=round_number, game_session=self.game_session)
        self.session.add(round)
        try:
            self.session.commit()
        except IntegrityError as e:
            logger.error(f"IntegrityError: {e}")
            raise RuntimeError("Some error occure during the game.")
        logger.info(
            f"Round created. Number: {round_number}. Game session: {self.game_session.id}"  # type: ignore
        )

        return round

    def make_move(self, strategy: StrategyEnum, emotion: str | None = None) -> None:
        """
        Make a move in the current round by setting the strategy for the current user.

        This method sets the strategy for the current round based on the identity of
        the current user. If the current user is Player A, it sets the strategy for
        Player A; if the current user is Player B, it sets the strategy for Player B.
        After setting the strategy, the round's state is saved to the session.

        :param strategy: The strategy that the current user has chosen (either COOPERATE or DEFECT).
        :type strategy: StrategyEnum
        :param emotion: temporary solution for testing period. will be removed later

        :raises RuntimeError: If the required attributes (current_user, game_session, or current_round) are not initialized.
        :raises ValueError: If the current user is not part of the game session.

        :return: None
        """
        self.check_started_game()
        round = self.get_current_round()

        match self.current_user.id:  # type: ignore
            case self.game_session.player_a_id:  # type: ignore
                round.playerA_strategy = strategy
                if emotion is not None:
                    round.playerA_emotion = emotion
            case self.game_session.player_b_id:  # type: ignore
                round.playerB_strategy = strategy
                if emotion is not None:
                    round.playerB_emotion = emotion
            case _:
                logger.error(
                    f"Current user {self.current_user.id} is not part of the game session. "  # type: ignore
                    f"player_a_id: {self.game_session.player_a_id} "
                    f"player_b_id: {self.game_session.player_b_id}"
                )
                raise ValueError(
                    self.tm._("The current user is not participating in a game session")
                )

        self.session.add(round)
        self.session.commit()

        logger.info(
            f"Make move. Game session: {self.game_session.id}. "  # type: ignore
            f"Round: {round.id}. "
            f"Player A strategy: {round.playerA_strategy}. "
            f"Player B strategy: {round.playerB_strategy}"
        )

    async def get_round_results(self, websocket: WebSocket) -> dict[str, Any]:
        """
        Retrieve the results of the current round, including strategies and payoffs.

        :return: A dictionary with strategies and payoffs for player A and player B.
        :raises RuntimeError: If the current round or game session is not initialized.
        :raises ValueError: If no matching strategy is found for the given strategies.
        :raises WebSocketDisconnect
        """
        self.check_started_game()
        while self._is_round_continue(self.current_round):  # type: ignore
            self.game_repo.refresh_game_session_round_object(self.current_round)  # type: ignore
            try:
                await websocket.send_json({"type": "heartbeat", "content": "ping"})
                client_answer = await websocket.receive_json()
                response = client_answer.get("heartbeat", "")
                if response != "pong":
                    logger.info(
                        f"pong message not received. Game session {self.game_session.id}"  # type: ignore
                        f"User: {self.current_user.email}"
                    )
                    raise WebSocketDisconnect(1000)
            except Exception as e:
                logger.info(
                    f"User left. WebSocket exception {e}. Game session {self.game_session.id}"  # type: ignore
                    f"User: {self.current_user.email}"
                )
                raise WebSocketDisconnect(1000)
            await asyncio.sleep(5)

        strategy_a = self.current_round.playerA_strategy  # type: ignore
        strategy_b = self.current_round.playerB_strategy  # type: ignore
        matching_strategy = None

        for strategy in self.game_session.game.strategies:  # type: ignore
            if (
                strategy.playerA_strategy == strategy_a
                and strategy.playerB_strategy == strategy_b
            ):
                matching_strategy = strategy
                break

        if matching_strategy is None:
            logger.error(f"No matching strategy found for {strategy_a} vs {strategy_b}")
            raise ValueError(
                f"No matching strategy found for {strategy_a} vs {strategy_b}"
            )

        self.current_round.playerA_payoff = matching_strategy.playerA_payoff  # type: ignore [union-attr]
        self.current_round.playerB_payoff = matching_strategy.playerB_payoff  # type: ignore [union-attr]

        self.session.add(self.current_round)
        self.session.commit()

        self.total_score_player_a += self.current_round.playerA_payoff  # type: ignore [union-attr]
        self.total_score_player_b += self.current_round.playerB_payoff  # type: ignore [union-attr]

        if self.current_round.playerB_emotion is not None:  # type: ignore
            avatar_url = f"{self.avatar_url}/{str(self.current_round.playerB_emotion).lower()}.mp4"  # type: ignore
        else:
            avatar_url = f"{self.avatar_url}/neutral.mp4"

        # TODO: temporary mock llm emotion
        if self.current_round.playerA_strategy == StrategyEnum.COOPERATE:  # type: ignore
            playerB_emotion = "happiness"
        else:
            playerB_emotion = random.choice(["sadness", "anger"])
        avatar_url = f"{self.avatar_url}/{playerB_emotion}.mp4"

        round_results = {
            "round_number": self.current_round.round_number,  # type: ignore [union-attr]
            "playerA_strategy": self.current_round.playerA_strategy,  # type: ignore [union-attr]
            "playerB_strategy": self.current_round.playerB_strategy,  # type: ignore [union-attr]
            "playerA_payoff": self.current_round.playerA_payoff,  # type: ignore [union-attr]
            "playerB_payoff": self.current_round.playerB_payoff,  # type: ignore [union-attr]
            "playerA_emotion": self.current_round.playerA_emotion,  # type: ignore
            # "playerB_emotion": self.current_round.playerB_emotion,  # type: ignore
            "playerB_emotion": playerB_emotion,
            "playerA_decision_scratchpad": self.current_round.playerA_decision_scratchpad,  # type: ignore
            "playerB_decision_scratchpad": self.current_round.playerB_decision_scratchpad,  # type: ignore
            "total_score_player_a": self.total_score_player_a,
            "total_score_player_b": self.total_score_player_b,
            "avatar_url": avatar_url,
        }
        if not any(
            r["round_number"] == round_results["round_number"]
            for r in self.game_history
        ):
            self.game_history.append(round_results)
        logger.info(
            f"Round results. Game session: {self.game_session.id}. {round_results}"  # type: ignore
        )

        return round_results

    def start_game(self) -> None:
        if self.game_session is None:
            logger.error("Method: start_game. Error: Game session not initialized.")
            raise RuntimeError(self.tm._("The game is not initialized"))

        if self.current_user is None:
            logger.error(
                "Method: start_game. Error: Required attributes are not initialized."
            )
            raise RuntimeError(self.tm._("The game is not initialized"))

        if (
            self.game_session.player_a_id is None
            or self.game_session.player_b_id is None
        ):
            logger.error(
                f"The game cannot be started without all users connecting. "
                f"player_a_id:{self.game_session.player_a_id}. player_b_id: {self.game_session.player_b_id}"
            )
            raise RuntimeError(
                self.tm._("The game cannot be launched without all users connecting.")
            )

        self.game_session.start_time = datetime.now()
        self.session.add(self.game_session)
        self.session.commit()
        self.game_session_repo.refresh_game_session_object(self.game_session)

        self.game_started = True

        if len(self.game_session.rounds) == 0:
            self.current_round = self.create_round(1)

    def stop_game(self) -> bool:
        self.check_started_game()
        need_stop = self.current_round.round_number >= self.max_rounds  # type: ignore

        if need_stop and self._is_round_completed(self.current_round):  # type: ignore
            self.game_session.end_time = datetime.now()  # type: ignore
            self.session.add(self.game_session)
            self.session.commit()
            self.increment_played_game()

        return need_stop

    def check_started_game(self) -> None:
        if not self.game_started:
            logger.error("Game not started")
            raise RuntimeError(self.tm._("The game has not started."))

    def get_check_emotions(self) -> bool:
        return self.check_emotions

    def get_demonstrate_emotions(self) -> bool:
        return self.demonstrate_emotions

    def get_game_name(self) -> str:
        return self.game_session.game.name.value  # type: ignore

    def get_strategies(self) -> list[GameStrategy]:
        return self.game_session.game.strategies  # type: ignore

    def get_emotion_name(self) -> str:
        return self.emotion_name

    def get_emotion_reason(self) -> str:
        return self.emotion_reason

    def get_max_rounds(self) -> int:
        return self.max_rounds

    def add_emotion_and_scratchpad(self, emotion: str, scratchpad: str) -> None:
        self.check_started_game()
        round = self.get_current_round()
        match self.current_user.id:  # type: ignore
            case self.game_session.player_a_id:  # type: ignore
                round.playerA_emotion = emotion
                round.playerA_decision_scratchpad = scratchpad
            case self.game_session.player_b_id:  # type: ignore
                round.playerB_emotion = emotion
                round.playerB_decision_scratchpad = scratchpad
            case _:
                logger.error("Current user is not part of the game session")
                raise ValueError(
                    self.tm._(
                        "The current user is not participating in a game session."
                    )
                )

        self.session.add(round)
        self.session.commit()

        logger.info(
            f"Add emotion {emotion} and scratchpad {scratchpad} to round: {round.id} "
            f"for user: {self.current_user.id} "  # type: ignore
        )

        self.session.add(round)
        self.session.commit()
        logger.info(
            f"Add scratchpad {scratchpad} to round: {round.id} for user: {self.current_user.id}"  # type: ignore
        )

    def add_move_time(self, move_time: int) -> None:
        self.check_started_game()
        round = self.get_current_round()

        match self.current_user.id:  # type: ignore
            case self.game_session.player_a_id:  # type: ignore
                round.playerA_move_time = move_time
            case self.game_session.player_b_id:  # type: ignore
                round.playerB_move_time = move_time
            case _:
                logger.error("Current user is not part of the game session")
                raise ValueError(
                    self.tm._(
                        "The current user is not participating in a game session."
                    )
                )

        self.session.add(round)
        self.session.commit()

        logger.info(
            f"Round: {round.id}. User: {self.current_user.id}. move time: {move_time}."  # type: ignore
        )

    def increment_played_game(self) -> None:
        self.game_config_service.increment_games_played()

    def get_game_results(self) -> dict[str, float]:
        """
        Retrieve the results of the current game.

        :return: A dictionary with payoffs for player A and player B.
        :raises RuntimeError: If the current round or game session is not initialized.
        """
        self.check_started_game()
        game_rounds = self.game_repo.get_game_session_rounds(self.game_session.id)  # type: ignore
        playerA_payoff = 0
        playerB_payoff = 0

        for round in game_rounds:
            if round.playerA_payoff is not None and round.playerB_payoff is not None:
                playerA_payoff += round.playerA_payoff
                playerB_payoff += round.playerB_payoff

        logger.info(
            f"Round results. Game session: {self.game_session.id}. "  # type: ignore
            f"Player A payoff: {playerA_payoff}. "
            f"Player B payoff: {playerB_payoff}. "
        )

        return {
            "playerA_payoff": playerA_payoff,
            "playerB_payoff": playerB_payoff,
        }

    async def waiting_session_filling(self, timeout: int) -> None:
        """
        Waiting for player_a and player_b to be added to the game session
        """
        await asyncio.wait_for(
            self._wait_for_players(),
            timeout=timeout,
        )

    def get_user_session_position(self) -> str:
        match self.current_user.id:  # type: ignore
            case self.game_session.player_a_id:  # type: ignore
                return "player_a"
            case self.game_session.player_b_id:  # type: ignore
                return "player_b"
            case _:
                return ""

    def get_current_round_number(self) -> int:
        round = self.get_current_round()
        return round.round_number

    def get_game_history(self) -> list[Any]:
        return self.game_history

    def get_game_session_id(self) -> str:
        return str(self.game_session.id)  # type: ignore

    def get_emotion_content(self) -> EmotionContent:
        return self.game_config_service.emotion_content

    async def _wait_for_players(self) -> None:
        while (
            self.game_session.player_a_id is None  # type: ignore
            or self.game_session.player_b_id is None  # type: ignore
        ):
            self.game_session_repo.refresh_game_session_object(self.game_session)  # type: ignore
            await asyncio.sleep(3)

    def _is_round_completed(self, round: GameRound) -> bool:
        return round.playerA_strategy is not None and round.playerB_strategy is not None

    def _is_round_continue(self, round: GameRound) -> bool:
        return round.playerA_strategy is None or round.playerB_strategy is None
