import uuid

from .game_config_emotion_base import GameConfigEmotionBase


class GameConfigEmotionPublic(GameConfigEmotionBase):
    id: uuid.UUID
