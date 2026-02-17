import uuid
from typing import TypedDict

from typing_extensions import NotRequired


class KwargsArguments(TypedDict):
    id: NotRequired[uuid.UUID]
    game_config_id: NotRequired[uuid.UUID]
    emotion_a: NotRequired[str]
    emotion_b: NotRequired[str]
    prompt: NotRequired[str]
    games_played: NotRequired[int]
    games_played_limit: NotRequired[int]
