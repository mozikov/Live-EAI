import uuid
from typing import TYPE_CHECKING

from sqlmodel import Field, Relationship

from .game_config_emotion_base import GameConfigEmotionBase

if TYPE_CHECKING:
    from .game_config_table import GameConfig


class GameConfigEmotion(GameConfigEmotionBase, table=True):
    __tablename__: str = "game_config_emotion"  # type: ignore

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    games_played: int = Field(default=0)
    game_config_id: uuid.UUID = Field(foreign_key="game_config.id", nullable=True)
    config: "GameConfig" = Relationship(back_populates="emotions")
