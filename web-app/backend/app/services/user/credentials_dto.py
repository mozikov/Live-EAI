from pydantic import BaseModel, EmailStr


class UserCredentialsDto(BaseModel):
    email: EmailStr
    password: str
