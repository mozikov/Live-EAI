from sqlmodel import Field

from app.models.user.user_base import UserBase


class UserCreate(UserBase):
    password: str = Field(min_length=8, max_length=40)
