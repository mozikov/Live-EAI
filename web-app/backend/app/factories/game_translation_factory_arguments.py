import uuid
from typing import TypedDict

from typing_extensions import NotRequired


class KwargsArguments(TypedDict):
    id: NotRequired[uuid.UUID]
    game_id: NotRequired[uuid.UUID]
    language: NotRequired[str]
    title: NotRequired[str]
    description: NotRequired[str]
