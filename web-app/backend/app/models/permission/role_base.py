from sqlmodel import Field, SQLModel


class RoleBase(SQLModel):
    name: str = Field(nullable=False, max_length=255)
