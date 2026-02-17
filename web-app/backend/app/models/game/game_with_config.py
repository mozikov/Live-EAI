import uuid

from pydantic import ConfigDict
from sqlmodel import SQLModel

from app.enums.games_enum import GamesEnum
from app.models.game.game_config_public import GameConfigPublic
from app.models.game.game_translation import GameTranslation


class GameWithConfig(SQLModel):
    id: uuid.UUID
    name: GamesEnum

    configs: list[GameConfigPublic]
    translations: list[GameTranslation]

    model_config = ConfigDict(from_attributes=True)  # type: ignore
