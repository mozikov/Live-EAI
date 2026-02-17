from sqlmodel import SQLModel

from app.models.user.user_public import UserPublic


class UsersPublic(SQLModel):
    data: list[UserPublic]
