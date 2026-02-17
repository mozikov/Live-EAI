from typing import TypedDict

from typing_extensions import NotRequired


class KwargsArguments(TypedDict):
    id: NotRequired[str]
    name: NotRequired[str]
