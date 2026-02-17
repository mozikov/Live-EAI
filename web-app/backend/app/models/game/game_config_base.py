from sqlmodel import Field, SQLModel

from app.enums.avatar_type import AvatarType
from app.enums.emotion_content import EmotionContent
from app.enums.opponent_type import OpponentType


# Shared properties
class GameConfigBase(SQLModel):
    n_steps: int = Field(
        ..., ge=1, le=20, description="Number of steps must be between 1 and 20"
    )
    need_check_emotions: bool
    need_demonstrate_emotions: bool
    memorize_seen_emotions: bool
    memorize_demonstrated_emotions: bool
    games_played_limit: int = Field(
        ...,
        ge=1,
        le=40,
        description="Limit number of played games must be between 1 and 40",
    )
    player_wait_timeout: int = Field(
        default=60, ge=1, description="Player wait timeout in seconds"
    )
    player_wait_timeout_long: int = Field(
        default=120, ge=1, description="Longer player wait timeout"
    )
    ai_wait_timeout_from: int = Field(
        default=60, ge=1, description="AI wait timeout range start"
    )
    ai_wait_timeout_to: int = Field(
        default=180, ge=1, description="AI wait timeout range end"
    )
    need_imitate_human: bool = Field(default=False, description="should imitate human")
    emotion_content: EmotionContent = Field(
        default=EmotionContent.VIDEO, nullable=False
    )
    opponent_type: OpponentType = Field(default=OpponentType.ANY, nullable=False)
    avatar_type: AvatarType = Field(default=AvatarType.MALE, nullable=False)
