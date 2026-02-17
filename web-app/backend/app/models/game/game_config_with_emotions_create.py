from sqlmodel import Field, SQLModel

from .game_config_emotion_create import GameConfigEmotionCreate


class GameConfigWIthEnotionsCreate(SQLModel):
    n_steps: int | None = Field(
        None, ge=1, le=20, description="Number of steps must be between 1 and 20"
    )
    need_check_emotions: bool | None = None
    need_demonstrate_emotions: bool | None = None
    memorize_seen_emotions: bool | None = None
    memorize_demonstrated_emotions: bool | None = None
    emotions: list[GameConfigEmotionCreate] | None = None
