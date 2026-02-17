from sqlmodel import Field, SQLModel

from app.enums.avatar_type import AvatarType
from app.enums.emotion_content import EmotionContent


# Shared properties
class GameConfigUpdate(SQLModel):
    n_steps: int | None = Field(
        None, ge=1, le=20, description="Number of steps must be between 1 and 20"
    )
    need_check_emotions: bool | None = None
    need_demonstrate_emotions: bool | None = None
    memorize_seen_emotions: bool | None = None
    memorize_demonstrated_emotions: bool | None = None
    games_played_limit: int | None = Field(
        None,
        ge=1,
        le=40,
        description="Limit number of played games must be between 1 and 40",
    )
    player_wait_timeout: int | None = Field(
        default=None, ge=1, description="Player wait timeout in seconds"
    )
    player_wait_timeout_long: int | None = Field(
        default=None, ge=1, description="Longer player wait timeout"
    )
    ai_wait_timeout_from: int | None = Field(
        default=None, ge=1, description="AI wait timeout range start"
    )
    ai_wait_timeout_to: int | None = Field(
        default=None, ge=1, description="AI wait timeout range end"
    )
    need_imitate_human: bool | None = Field(
        default=None, description="should imitate human"
    )
    emotion_content: EmotionContent | None = Field(default=None, nullable=False)
    avatar_type: AvatarType | None = Field(default=None, nullable=False)
