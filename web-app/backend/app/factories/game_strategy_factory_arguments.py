import uuid
from typing import TypedDict

from typing_extensions import NotRequired

from app.enums.strategy_enum import StrategyEnum


class KwargsArguments(TypedDict):
    id: NotRequired[uuid.UUID]
    game_id: NotRequired[uuid.UUID]
    playerA_strategy: NotRequired[StrategyEnum]
    playerB_strategy: NotRequired[StrategyEnum]
    playerA_payoff: NotRequired[int]
    playerB_payoff: NotRequired[int]
