import uuid
from typing import TYPE_CHECKING

from sqlmodel import Field, Relationship, SQLModel

from app.enums.strategy_enum import StrategyEnum

if TYPE_CHECKING:
    from .game_session_table import GameSession


class GameRound(SQLModel, table=True):
    __tablename__: str = "game_round"  # type: ignore

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)

    round_number: int = Field(nullable=False)

    playerA_strategy: StrategyEnum | None = Field(default=None, nullable=True)
    playerB_strategy: StrategyEnum | None = Field(default=None, nullable=True)
    playerA_payoff: int | None = Field(default=None, nullable=True)
    playerB_payoff: int | None = Field(default=None, nullable=True)
    playerA_emotion: str | None = Field(default=None, nullable=True)
    playerB_emotion: str | None = Field(default=None, nullable=True)
    playerA_decision_scratchpad: str | None = Field(default=None, nullable=True)
    playerB_decision_scratchpad: str | None = Field(default=None, nullable=True)
    playerA_move_time: float | None = Field(default=None)
    playerB_move_time: float | None = Field(default=None)

    game_session_id: uuid.UUID = Field(foreign_key="game_session.id", nullable=False)
    game_session: "GameSession" = Relationship(back_populates="rounds")
