import uuid

from app.models.game.game_base import GameBase


class GamePublic(GameBase):
    id: uuid.UUID
    title: str
    description: str | None
