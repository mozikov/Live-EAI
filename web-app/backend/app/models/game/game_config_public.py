import uuid

from .game_config_base import GameConfigBase
from .game_config_emotion_public import GameConfigEmotionPublic


class GameConfigPublic(GameConfigBase):
    id: uuid.UUID
    emotions: list[GameConfigEmotionPublic]
