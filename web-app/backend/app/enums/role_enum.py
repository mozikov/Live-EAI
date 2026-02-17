from enum import Enum


class RoleEnum(Enum):
    ADMIN = "admin"
    USER = "user"

    @classmethod
    def try_from(cls, value: str) -> "RoleEnum":
        try:
            return cls(value)
        except ValueError:
            raise ValueError(f"{value} is not a valid {cls.__name__}")

    @classmethod
    def cases(cls) -> list[str]:
        return [member.value for member in cls]
