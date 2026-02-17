import uuid
from itertools import product

from sqlmodel import Session

from app.infrastructure.config import settings
from app.enums.avatar_type import AvatarType
from app.enums.emotion_content import EmotionContent
from app.enums.opponent_type import OpponentType
from app.infrastructure.logging_config import logger
from app.models.game.game_config_create import GameConfigCreate
from app.models.game.game_config_emotion_table import GameConfigEmotion
from app.models.game.game_config_table import GameConfig
from app.models.game.game_config_with_emotions_create import (
    GameConfigWIthEnotionsCreate,
)
from app.models.game.game_session_table import GameSession
from app.models.game.game_table import Game
from app.repositories.game_repository import GameRepository
from app.services.translation_manager import TranslationManager


class GameConfigService:
    _game: Game | None = None
    _current_config: GameConfig | None = None
    _game_config_emotion: GameConfigEmotion | None = None

    def __init__(
        self,
        session: Session,
    ):
        self._session = session
        self.game_repo = GameRepository(session)
        self.tm = TranslationManager()

    @property
    def game(self) -> Game | None:
        return self._game

    @game.setter
    def game(self, game: Game) -> None:
        self._game = game
        self._current_config, self._game_config_emotion = self._get_least_played_config(
            game.id
        )

    @property
    def number_of_rounds(self) -> int:
        if self._current_config is None:
            logger.error("GameConfigService Error: Game config is not found")
            raise RuntimeError(self.tm._("Game config is not found. Try again later."))

        return int(self._current_config.n_steps)

    @property
    def need_check_emotions(self) -> bool:
        if self._current_config is None:
            logger.error("GameConfigService Error: Game config is not found")
            raise RuntimeError(self.tm._("Game config is not found. Try again later."))

        return bool(self._current_config.need_check_emotions)

    @property
    def need_demonstrate_emotions(self) -> bool:
        if self._current_config is None:
            logger.error("GameConfigService Error: Game config is not found")
            raise RuntimeError(self.tm._("Game config is not found. Try again later."))

        return bool(self._current_config.need_demonstrate_emotions)

    @property
    def emotion_reason(self) -> str:
        # Return "simple" as the emotion reason key for llm-framework
        # The prompt field is not used as emotion_reason must be a valid key
        # (simple, situation_coplayer, situation_external)
        return settings.LLM_EMOTION_REASON

    @property
    def emotion_a(self) -> str:
        if self._game_config_emotion is None:
            logger.error("GameConfigService Error: Game config emotion is not found")
            raise RuntimeError(self.tm._("Game config is not found. Try again later."))

        return self._game_config_emotion.emotion_a

    @property
    def emotion_b(self) -> str:
        if self._game_config_emotion is None:
            logger.error("GameConfigService Error: Game config emotion is not found")
            raise RuntimeError(self.tm._("Game config is not found. Try again later."))

        return self._game_config_emotion.emotion_b

    @property
    def player_wait_timeout(self) -> int:
        if self._current_config is None:
            logger.error(
                "GameConfigService Error player_wait_timeout: Game config is not found"
            )
            raise RuntimeError(self.tm._("Game config is not found. Try again later."))

        return self._current_config.player_wait_timeout

    @property
    def player_wait_timeout_long(self) -> int:
        if self._current_config is None:
            logger.error(
                "GameConfigService Error player_wait_timeout_long: Game config is not found"
            )
            raise RuntimeError(self.tm._("Game config is not found. Try again later."))

        return self._current_config.player_wait_timeout_long

    @property
    def ai_wait_timeout_from(self) -> int:
        if self._current_config is None:
            logger.error(
                "GameConfigService Error ai_wait_timeout_from: Game config is not found"
            )
            raise RuntimeError(self.tm._("Game config is not found. Try again later."))

        return self._current_config.ai_wait_timeout_from

    @property
    def ai_wait_timeout_to(self) -> int:
        if self._current_config is None:
            logger.error(
                "GameConfigService Error ai_wait_timeout_to: Game config is not found"
            )
            raise RuntimeError(self.tm._("Game config is not found. Try again later."))

        return self._current_config.ai_wait_timeout_to

    @property
    def need_imitate_human(self) -> bool:
        if self._current_config is None:
            logger.error(
                "GameConfigService Error need_imitate_human: Game config is not found"
            )
            raise RuntimeError(self.tm._("Game config is not found. Try again later."))

        return bool(self._current_config.need_imitate_human)

    @property
    def opponent_type(self) -> OpponentType:
        if self._current_config is None:
            logger.error(
                "GameConfigService Error opponent_type: Game config is not found"
            )
            raise RuntimeError(self.tm._("Game config is not found. Try again later."))

        return self._current_config.opponent_type

    @property
    def emotion_content(self) -> EmotionContent:
        if self._current_config is None:
            logger.error(
                "GameConfigService Error emotion_content: Game config is not found"
            )
            raise RuntimeError(self.tm._("Game config is not found. Try again later."))

        return self._current_config.emotion_content

    @property
    def avatar_type(self) -> AvatarType:
        if self._current_config is None:
            logger.error(
                "GameConfigService Error avatar_type: Game config is not found"
            )
            raise RuntimeError(self.tm._("Game config is not found. Try again later."))

        return self._current_config.avatar_type

    @property
    def game_config_id(self) -> uuid.UUID:
        if self._current_config is None:
            logger.error("GameConfigService Error: Game config is not found")
            raise RuntimeError(self.tm._("Game config is not found. Try again later."))

        return self._current_config.id

    @property
    def game_config_emotion_id(self) -> uuid.UUID:
        if self._game_config_emotion is None:
            logger.error("GameConfigService Error: Game config emotion is not found")
            raise RuntimeError(self.tm._("Game config is not found. Try again later."))

        return self._game_config_emotion.id

    @property
    def game_config(self) -> GameConfig:
        if self._current_config is None:
            logger.error("GameConfigService Error: Game config is not found")
            raise RuntimeError(self.tm._("Game config is not found. Try again later."))

        return self._current_config

    @property
    def game_config_emotionig(self) -> GameConfigEmotion:
        if self._game_config_emotion is None:
            logger.error("GameConfigService Error: Game config emotion is not found")
            raise RuntimeError(self.tm._("Game config is not found. Try again later."))

        return self._game_config_emotion

    def init_from_game_session(self, game_session: GameSession) -> None:
        self._game = game_session.game
        self._current_config = game_session.config
        self._game_config_emotion = game_session.emotion
        logger.info(
            "GameConfigService initialized from game session"
            f" game id {game_session.game.id}"
            f" game config id {game_session.config.id}"
            f" game config emotion id {game_session.emotion.id}"
        )

    def increment_games_played(self) -> None:
        if self._current_config is None or self._game_config_emotion is None:
            logger.error("GameConfigService Error: Game is not initialized")
            raise RuntimeError(self.tm._("The game is not initialized"))

        self._current_config.games_played += 1
        self._game_config_emotion.games_played += 1
        self._session.merge(self._current_config)
        self._session.merge(self._game_config_emotion)
        self._session.commit()

    def fill_game_cofigs(
        self, game_config: GameConfigWIthEnotionsCreate
    ) -> list[GameConfigCreate]:
        params = {
            "n_steps": game_config.n_steps,
            "need_check_emotions": game_config.need_check_emotions,
            "need_demonstrate_emotions": game_config.need_demonstrate_emotions,
            "memorize_seen_emotions": game_config.memorize_seen_emotions,
            "memorize_demonstrated_emotions": game_config.memorize_demonstrated_emotions,
        }

        fixed_params = {k: v for k, v in params.items() if v is not None}
        unfixed_params = {k: [True, False] for k, v in params.items() if v is None}

        if not unfixed_params:
            return [GameConfigCreate(**fixed_params)]

        all_combinations = list(product(*unfixed_params.values()))

        result_configs = []
        for combination in all_combinations:
            config_dict = dict(zip(unfixed_params.keys(), combination, strict=False))
            config_dict.update(fixed_params)  # type: ignore
            result_configs.append(GameConfigCreate(**config_dict))

        return result_configs

    def _get_least_played_config(
        self, game_id: uuid.UUID
    ) -> tuple[GameConfig, GameConfigEmotion]:
        least_played_config = self.game_repo.get_least_played_config(game_id)
        if least_played_config is None:
            logger.error("GameConfigService Error: least played config is not found")
            raise RuntimeError(
                self.tm._(
                    "There are no available configurations for the game. Try again later."
                )
            )

        least_played_config_emotion = self.game_repo.get_least_played_config_emotion(
            least_played_config.id
        )
        if least_played_config_emotion is None:
            logger.error(
                f"GameConfigService Error: least played config emotion is not found with config id: {least_played_config.id}"
            )
            raise RuntimeError(
                self.tm._(
                    "There are no available configurations for the game. Try again later."
                )
            )

        return (least_played_config, least_played_config_emotion)
