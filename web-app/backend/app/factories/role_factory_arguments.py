from typing import TypedDict

from typing_extensions import NotRequired

from app.models.permission.permission_table import Permission


class KwargsArguments(TypedDict):
    id: NotRequired[str]
    name: NotRequired[str]
    permissions: NotRequired[list[Permission]]
