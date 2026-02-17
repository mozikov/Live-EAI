import uuid
from random import choice

from faker import Faker
from sqlmodel import Session
from typing_extensions import Unpack

from app.enums.avatar_type import AvatarType
from app.enums.emotion_content import EmotionContent
from app.enums.games_enum import GamesEnum
from app.enums.opponent_type import OpponentType
from app.factories.game_config_factory_arguments import KwargsArguments
from app.factories.game_factory import GameFactory
from app.models.game.game_config_table import GameConfig
from app.repositories.game_repository import GameRepository


class GameConfigFactory:
    def __init__(self, session: Session | None = None):
        self.session = session
        self.fake = Faker()

    def build(self, **kwargs: Unpack[KwargsArguments]) -> GameConfig:
        game_id = kwargs.get("game_id")
        if game_id is None:
            game_id = self._get_game_id()

        games_played = kwargs.get("games_played")
        if games_played is None:
            games_played = self.fake.pyint(0, 10)

        games_played_limit = kwargs.get("games_played_limit")
        if games_played_limit is None:
            games_played_limit = games_played + self.fake.pyint(0, 10)
            if games_played_limit == 0:
                games_played_limit += self.fake.pyint(3, 10)

        ai_wait_timeout_from = kwargs.get("ai_wait_timeout_from", self.fake.pyint(3, 6))
        ai_wait_timeout_to = kwargs.get("ai_wait_timeout_to")
        if ai_wait_timeout_to is None:
            ai_wait_timeout_to = ai_wait_timeout_from + self.fake.pyint(1, 5)

        return GameConfig(
            id=kwargs.get("id", uuid.uuid4()),
            game_id=game_id,
            n_steps=kwargs.get("n_steps", self.fake.pyint(2, 10)),
            games_played=games_played,
            games_played_limit=games_played_limit,
            need_check_emotions=kwargs.get("need_check_emotions", self.fake.pybool()),
            need_demonstrate_emotions=kwargs.get(
                "need_demonstrate_emotions", self.fake.pybool()
            ),
            memorize_seen_emotions=kwargs.get(
                "memorize_seen_emotions", self.fake.pybool()
            ),
            memorize_demonstrated_emotions=kwargs.get(
                "memorize_demonstrated_emotions", self.fake.pybool()
            ),
            player_wait_timeout=kwargs.get(
                "player_wait_timeout", self.fake.pyint(3, 10)
            ),
            player_wait_timeout_long=kwargs.get(
                "player_wait_timeout_long", self.fake.pyint(10, 20)
            ),
            ai_wait_timeout_from=ai_wait_timeout_from,
            ai_wait_timeout_to=ai_wait_timeout_to,
            need_imitate_human=kwargs.get("need_imitate_human", self.fake.pybool()),
            emotion_content=kwargs.get("emotion_content", choice(list(EmotionContent))),
            opponent_type=kwargs.get("opponent_type", OpponentType.ANY),
            avatar_type=kwargs.get("avatar_type", choice(list(AvatarType))),
        )

    def create(self, **kwargs: Unpack[KwargsArguments]) -> GameConfig:
        game_config = self.build(**kwargs)

        if self.session is None:
            raise RuntimeError("No session provided.")

        self.session.add(game_config)
        self.session.commit()

        return game_config

    def build_batch(
        self, size: int, **kwargs: Unpack[KwargsArguments]
    ) -> list[GameConfig]:
        return [self.build(**kwargs) for _ in range(size)]

    def create_batch(
        self, size: int, **kwargs: Unpack[KwargsArguments]
    ) -> list[GameConfig]:
        game_strategies = [self.build(**kwargs) for _ in range(size)]

        if self.session is None:
            raise RuntimeError("No session provided.")

        self.session.bulk_save_objects(game_strategies)
        self.session.commit()

        return game_strategies

    def _get_game_id(self) -> uuid.UUID:
        if self.session is None:
            raise RuntimeError("No session provided.")

        game_repo = GameRepository(self.session)
        game = game_repo.get_by_name(GamesEnum.PRISONER)

        if game is None:
            game_factory = GameFactory(self.session)
            game = game_factory.create(name=GamesEnum.PRISONER)

        return game.id
