import uuid

from sqlmodel import Field, SQLModel


class UserRoleLink(SQLModel, table=True):
    __tablename__: str = "user_has_roles"  # type: ignore

    user_id: uuid.UUID | None = Field(
        default=None, foreign_key="user.id", primary_key=True
    )
    role_id: uuid.UUID | None = Field(
        default=None, foreign_key="roles.id", primary_key=True
    )
