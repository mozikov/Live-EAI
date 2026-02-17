from sqlmodel import Field, SQLModel


class GameTranslationCreate(SQLModel):
    language: str = Field(max_length=10, nullable=False)
    title: str = Field(nullable=False, max_length=255)
    description: str | None = Field(default=None)
