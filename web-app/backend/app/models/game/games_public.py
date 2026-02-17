from sqlmodel import SQLModel

from app.models.game.game_public import GamePublic


class GamesPublic(SQLModel):
    data: list[GamePublic]
