import uuid

from sqlmodel import Field, Relationship

from app.models.game.game_base import GameBase
from app.models.game_strategy.game_strategy_table import GameStrategy

from .game_config_table import GameConfig
from .game_session_table import GameSession
from .game_translation import GameTranslation


class Game(GameBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)

    sessions: list[GameSession] = Relationship(back_populates="game")
    strategies: list[GameStrategy] = Relationship(back_populates="game")
    configs: list[GameConfig] = Relationship(back_populates="game")
    translations: list[GameTranslation] = Relationship(back_populates="game")
