from sqlmodel import Field

from app.enums.games_enum import GamesEnum
from app.models.game.game_base import GameBase


class GameUpdate(GameBase):
    title: str | None = Field(default=None, min_length=1, max_length=255)
    name: GamesEnum | None = Field(default=None)  # type: ignore
    description: str | None = Field(default=None)
