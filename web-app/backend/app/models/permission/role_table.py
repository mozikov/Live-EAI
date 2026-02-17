import uuid
from typing import TYPE_CHECKING

from sqlmodel import Field, Relationship

from app.models.permission.role_base import RoleBase

from .permission_table import Permission
from .role_permission_link import RolePermissionLink
from .user_role_link import UserRoleLink

if TYPE_CHECKING:
    from app.models.user.user_table import User


class Role(RoleBase, table=True):
    __tablename__: str = "roles"  # type: ignore

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)

    permissions: list[Permission] = Relationship(
        back_populates="roles", link_model=RolePermissionLink
    )
    users: list["User"] = Relationship(back_populates="roles", link_model=UserRoleLink)
