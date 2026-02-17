import uuid
from typing import TYPE_CHECKING

from sqlmodel import Field, Relationship

from .game_config_base import GameConfigBase
from .game_config_emotion_table import GameConfigEmotion

if TYPE_CHECKING:
    from .game_table import Game


class GameConfig(GameConfigBase, table=True):
    __tablename__: str = "game_config"  # type: ignore
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    games_played: int = Field(default=0)
    game_id: uuid.UUID = Field(foreign_key="game.id", nullable=True)
    game: "Game" = Relationship(back_populates="configs")
    emotions: list[GameConfigEmotion] = Relationship(back_populates="config")
