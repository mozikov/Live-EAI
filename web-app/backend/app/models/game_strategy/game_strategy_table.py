import uuid
from typing import TYPE_CHECKING

from sqlmodel import Field, Relationship

from app.models.game_strategy.game_strategy_base import GameStrategyBase

if TYPE_CHECKING:
    from app.models.game.game_table import Game


class GameStrategy(GameStrategyBase, table=True):
    __tablename__: str = "game_strategy"  # type: ignore

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    game_id: uuid.UUID = Field(foreign_key="game.id", nullable=False)
    game: "Game" = Relationship(back_populates="strategies")
