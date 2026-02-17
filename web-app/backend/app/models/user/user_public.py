import uuid

from app.models.permission.role_public import RolePublic
from app.models.user.user_base import UserBase


class UserPublic(UserBase):
    id: uuid.UUID
    roles: list[RolePublic]
