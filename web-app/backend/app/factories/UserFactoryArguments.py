from typing import TypedDict

from typing_extensions import NotRequired

from app.enums.gender_enum import GenderEnum
from app.models.permission.role_table import Role


class KwargsArguments(TypedDict):
    id: NotRequired[str]
    email: NotRequired[str]
    hashed_password: NotRequired[str]
    full_name: NotRequired[str]
    is_active: NotRequired[bool]
    is_agreed: NotRequired[bool]
    age: NotRequired[int]
    gender: NotRequired[GenderEnum]
    is_employed: NotRequired[bool]
    is_studying: NotRequired[bool]
    workplace: NotRequired[str]
    studyplace: NotRequired[str]
    roles: NotRequired[list[Role]]
