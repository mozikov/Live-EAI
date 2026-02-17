import uuid

from sqlmodel import Field, Relationship

from app.models.permission.role_table import Role
from app.models.permission.user_role_link import UserRoleLink
from app.models.user.user_base import UserBase


class User(UserBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    hashed_password: str

    roles: list[Role] = Relationship(back_populates="users", link_model=UserRoleLink)
