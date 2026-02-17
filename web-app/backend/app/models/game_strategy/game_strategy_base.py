from sqlmodel import SQLModel

from app.enums.strategy_enum import StrategyEnum


# Shared properties
class GameStrategyBase(SQLModel):
    playerA_strategy: StrategyEnum
    playerB_strategy: StrategyEnum
    playerA_payoff: int
    playerB_payoff: int
