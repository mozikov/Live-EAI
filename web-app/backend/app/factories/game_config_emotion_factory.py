import uuid

from faker import Faker
from sqlmodel import Session
from typing_extensions import Unpack

from app.factories.game_config_emotion_factory_arguments import KwargsArguments
from app.factories.game_config_factory import GameConfigFactory
from app.models.game.game_config_emotion_table import GameConfigEmotion


class GameConfigEmotionFactory:
    def __init__(self, session: Session | None = None):
        self.session = session
        self.fake = Faker()

    def build(self, **kwargs: Unpack[KwargsArguments]) -> GameConfigEmotion:
        game_config_id = kwargs.get("game_config_id")
        if game_config_id is None:
            game_config_id = self._get_config_id()

        games_played = kwargs.get("games_played")
        if games_played is None:
            games_played = self.fake.pyint(0, 10)

        games_played_limit = kwargs.get("games_played_limit")
        if games_played_limit is None:
            games_played_limit = games_played + self.fake.pyint(0, 10)
            if games_played_limit == 0:
                games_played_limit += self.fake.pyint(3, 10)

        return GameConfigEmotion(
            id=kwargs.get("id", uuid.uuid4()),
            game_config_id=game_config_id,
            emotion_a=kwargs.get("emotion_a", self.fake.word()),
            emotion_b=kwargs.get("emotion_b", self.fake.word()),
            prompt=kwargs.get("prompt", self.fake.text()),
            games_played=games_played,
            games_played_limit=games_played_limit,
        )

    def create(self, **kwargs: Unpack[KwargsArguments]) -> GameConfigEmotion:
        game_config_emotion = self.build(**kwargs)

        if self.session is None:
            raise RuntimeError("No session provided.")

        self.session.add(game_config_emotion)
        self.session.commit()

        return game_config_emotion

    def build_batch(
        self, size: int, **kwargs: Unpack[KwargsArguments]
    ) -> list[GameConfigEmotion]:
        return [self.build(**kwargs) for _ in range(size)]

    def create_batch(
        self, size: int, **kwargs: Unpack[KwargsArguments]
    ) -> list[GameConfigEmotion]:
        game_strategies = [self.build(**kwargs) for _ in range(size)]

        if self.session is None:
            raise RuntimeError("No session provided.")

        self.session.bulk_save_objects(game_strategies)
        self.session.commit()

        return game_strategies

    def _get_config_id(self) -> uuid.UUID:
        game_config_factory = GameConfigFactory(self.session)
        config = game_config_factory.create()

        return config.id

    def create_from(
        self, emotions: list[dict[str, str]], game_config_id: uuid.UUID
    ) -> list[GameConfigEmotion]:
        """Creates GameConfigEmotion from emotions list with a given game_config_id"""
        game_strategies = [
            self.build(game_config_id=game_config_id, **emotion)  # type: ignore
            for emotion in emotions
        ]

        if self.session is None:
            raise RuntimeError("No session provided.")

        self.session.bulk_save_objects(game_strategies)
        self.session.commit()

        return game_strategies
