import uuid
from typing import TYPE_CHECKING

from sqlmodel import Field, Relationship, SQLModel

if TYPE_CHECKING:
    from .game_table import Game


class GameTranslation(SQLModel, table=True):
    __tablename__: str = "game_translation"  # type: ignore
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    game_id: uuid.UUID = Field(foreign_key="game.id", nullable=False)
    language: str = Field(max_length=10, nullable=False)
    title: str = Field(nullable=False, max_length=255)
    description: str | None = Field(default=None)
    game: "Game" = Relationship(back_populates="translations")
