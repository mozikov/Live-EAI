import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlmodel import Field, Relationship, SQLModel

from .game_round_table import GameRound

if TYPE_CHECKING:
    from .game_config_emotion_table import GameConfigEmotion
    from .game_config_table import GameConfig
    from .game_table import Game


class GameSession(SQLModel, table=True):
    __tablename__: str = "game_session"  # type: ignore

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    game_ws_id: str | None = Field(default=None, nullable=True)

    player_a_id: uuid.UUID = Field(foreign_key="user.id", nullable=True)
    player_b_id: uuid.UUID = Field(foreign_key="user.id", nullable=True)
    config_id: uuid.UUID = Field(foreign_key="game_config.id", nullable=True)
    emotion_id: uuid.UUID = Field(foreign_key="game_config_emotion.id", nullable=True)

    rounds: list[GameRound] = Relationship(back_populates="game_session")

    start_time: datetime | None = Field(default=None)
    end_time: datetime | None = Field(default=None)

    game_id: uuid.UUID = Field(foreign_key="game.id", nullable=False)
    game: "Game" = Relationship(back_populates="sessions")
    config: "GameConfig" = Relationship()
    emotion: "GameConfigEmotion" = Relationship()
