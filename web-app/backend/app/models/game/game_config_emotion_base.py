from sqlmodel import Field, SQLModel


# Shared properties
class GameConfigEmotionBase(SQLModel):
    emotion_a: str = Field(..., max_length=255)
    emotion_b: str = Field(..., max_length=255)
    prompt: str
    games_played_limit: int = Field(
        ...,
        ge=1,
        le=40,
        description="Limit number of played games must be between 1 and 40",
    )
