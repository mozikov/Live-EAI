import uuid
from datetime import datetime

from sqlmodel import Field, SQLModel


class UserActionLog(SQLModel, table=True):
    __tablename__ = "user_action_log"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)

    session_id: str = Field(nullable=False, max_length=32)
    user_id: uuid.UUID = Field(foreign_key="user.id", nullable=False)
    action: str = Field(nullable=False, max_length=128)
    ts: datetime | None = Field(default=None, nullable=True)