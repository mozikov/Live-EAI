from pydantic import EmailStr
from sqlmodel import SQLModel


class UserResendActivation(SQLModel):
    email: EmailStr
