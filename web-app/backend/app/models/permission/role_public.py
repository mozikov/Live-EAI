import uuid

from app.models.permission.permission_public import PermissionPublic
from app.models.permission.role_base import RoleBase


class RolePublic(RoleBase):
    id: uuid.UUID
    permissions: list[PermissionPublic]
