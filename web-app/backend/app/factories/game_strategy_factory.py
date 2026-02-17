import uuid
from random import choice

from faker import Faker
from sqlmodel import Session
from typing_extensions import Unpack

from app.enums.strategy_enum import StrategyEnum
from app.factories.game_strategy_factory_arguments import KwargsArguments
from app.models.game_strategy.game_strategy_table import GameStrategy


class GameStrategyFactory:
    def __init__(self, session: Session | None = None):
        self.session = session
        self.fake = Faker()

    def build(self, **kwargs: Unpack[KwargsArguments]) -> GameStrategy:
        return GameStrategy(
            id=kwargs.get("id", uuid.uuid4()),
            game_id=kwargs.get("game_id", uuid.uuid4()),
            playerA_strategy=kwargs.get("playerA_strategy", choice(list(StrategyEnum))),
            playerB_strategy=kwargs.get("playerB_strategy", choice(list(StrategyEnum))),
            playerA_payoff=kwargs.get("playerA_payoff", self.fake.pyint()),
            playerB_payoff=kwargs.get("playerB_payoff", self.fake.pyint()),
        )

    def create(self, **kwargs: Unpack[KwargsArguments]) -> GameStrategy:
        game_strategy = self.build(**kwargs)

        if self.session is None:
            raise RuntimeError("No session provided.")

        self.session.add(game_strategy)
        self.session.commit()

        return game_strategy

    def build_batch(
        self, size: int, **kwargs: Unpack[KwargsArguments]
    ) -> list[GameStrategy]:
        return [self.build(**kwargs) for _ in range(size)]

    def create_batch(
        self, size: int, **kwargs: Unpack[KwargsArguments]
    ) -> list[GameStrategy]:
        game_strategies = [self.build(**kwargs) for _ in range(size)]

        if self.session is None:
            raise RuntimeError("No session provided.")

        self.session.bulk_save_objects(game_strategies)
        self.session.commit()

        return game_strategies
