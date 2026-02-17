from enum import Enum


class BaseEnum(Enum):
    @classmethod
    def _missing_(cls, value):  # type: ignore [no-untyped-def]
        for member in cls:
            if isinstance(value, str) and member.value == value.upper():
                return member

    @classmethod
    def keys(cls) -> list[str]:
        """Get all available keys.

        Returns:
            list[str]: list of keys
        """
        return cls._member_names_

    @classmethod
    def values(cls) -> list[str]:
        """Get all available values.

        Returns:
            list[str]: list of values
        """
        return list(cls._value2member_map_.keys())

    @classmethod
    def try_from(cls, value: str) -> "BaseEnum":
        try:
            return cls(value)
        except ValueError:
            raise ValueError(f"{value} is not a valid {cls.__name__}")
