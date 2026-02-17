from sqlmodel import SQLModel


class GameTranslationUpdate(SQLModel):
    language: str | None = None
    title: str | None = None
    description: str | None = None
