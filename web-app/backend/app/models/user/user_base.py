from pydantic import EmailStr, field_validator
from sqlmodel import Field, SQLModel

from app.enums.gender_enum import GenderEnum
from app.services.translation_manager import TranslationManager


class UserBase(SQLModel):
    email: EmailStr = Field(unique=True, index=True, max_length=255)
    is_active: bool = False
    is_agreed: bool = False
    full_name: str = Field(max_length=255)
    age: int = Field(ge=0)
    gender: GenderEnum
    is_employed: bool | None = Field(default=None)
    is_studying: bool | None = Field(default=None)
    workplace: str | None = Field(default=None, max_length=255)
    studyplace: str | None = Field(default=None, max_length=255)

    @field_validator("full_name", mode="before")
    def validate_full_name(cls, value: str) -> str:
        if not value.strip():
            tm = TranslationManager()
            raise ValueError(tm._("Full name must not be empty"))

        return value
