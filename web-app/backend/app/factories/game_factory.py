import uuid
from random import choice

from faker import Faker
from sqlmodel import Session
from typing_extensions import Unpack

from app.enums.games_enum import GamesEnum
from app.factories.game_factory_arguments import KwargsArguments
from app.models.game.game_table import Game


class GameFactory:
    def __init__(self, session: Session | None = None):
        self.session = session
        self.fake = Faker()

    def build(self, **kwargs: Unpack[KwargsArguments]) -> Game:
        return Game(
            id=kwargs.get("id", uuid.uuid4()),
            name=kwargs.get("name", choice(list(GamesEnum))),
        )

    def create(self, **kwargs: Unpack[KwargsArguments]) -> Game:
        game = self.build(**kwargs)

        if self.session is None:
            raise RuntimeError("No session provided.")

        self.session.add(game)
        self.session.commit()

        return game

    def build_batch(self, size: int, **kwargs: Unpack[KwargsArguments]) -> list[Game]:
        return [self.build(**kwargs) for _ in range(size)]

    def create_batch(self, size: int, **kwargs: Unpack[KwargsArguments]) -> list[Game]:
        games = [self.build(**kwargs) for _ in range(size)]

        if self.session is None:
            raise RuntimeError("No session provided.")

        self.session.bulk_save_objects(games)
        self.session.commit()

        return games
