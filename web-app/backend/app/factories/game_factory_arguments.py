from typing import TypedDict

from typing_extensions import NotRequired

from app.enums.games_enum import GamesEnum


class KwargsArguments(TypedDict):
    id: NotRequired[str]
    name: NotRequired[GamesEnum]
