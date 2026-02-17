import uuid
from typing import TYPE_CHECKING

from sqlmodel import Field, Relationship

from app.models.permission.permission_base import PermissionBase

from .role_permission_link import RolePermissionLink

if TYPE_CHECKING:
    from .role_table import Role


class Permission(PermissionBase, table=True):
    __tablename__: str = "permissions"  # type: ignore

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)

    roles: list["Role"] = Relationship(
        back_populates="permissions", link_model=RolePermissionLink
    )
