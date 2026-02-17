import uuid

from sqlmodel import Field, SQLModel


class RolePermissionLink(SQLModel, table=True):
    __tablename__: str = "role_has_permissions"  # type: ignore

    role_id: uuid.UUID | None = Field(
        default=None, foreign_key="roles.id", primary_key=True
    )
    permission_id: uuid.UUID | None = Field(
        default=None, foreign_key="permissions.id", primary_key=True
    )
