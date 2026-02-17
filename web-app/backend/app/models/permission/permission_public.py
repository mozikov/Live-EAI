import uuid

from .permission_base import PermissionBase


class PermissionPublic(PermissionBase):
    id: uuid.UUID
