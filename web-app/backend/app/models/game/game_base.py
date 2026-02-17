from sqlmodel import SQLModel

from app.enums.games_enum import GamesEnum


# Shared properties
class GameBase(SQLModel):
    name: GamesEnum
