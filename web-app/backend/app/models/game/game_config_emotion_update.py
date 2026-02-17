from sqlmodel import Field, SQLModel


class GameConfigEmotionUpdate(SQLModel):
    emotion_a: str | None = Field(default=None, min_length=1, max_length=255)
    emotion_b: str | None = Field(default=None, min_length=1, max_length=255)
    prompt: str | None = Field(default=None, min_length=10)
    games_played_limit: int | None = Field(
        None,
        ge=1,
        le=40,
        description="Limit number of played games must be between 1 and 40",
    )
