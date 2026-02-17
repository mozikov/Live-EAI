from sqlmodel import Field, SQLModel


class PermissionBase(SQLModel):
    name: str = Field(nullable=False, max_length=255)
