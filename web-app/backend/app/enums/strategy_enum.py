import enum


class StrategyEnum(str, enum.Enum):
    COOPERATE = "Cooperate"
    DEFECT = "Defect"

    @classmethod
    def from_value(cls, value: str) -> "StrategyEnum":
        """
        Converts a string value to the corresponding StrategyEnum member.

        :param value: The string value to convert.
        :return: The corresponding StrategyEnum member.
        :raises ValueError: If the value is not a valid StrategyEnum member.
        """
        for member in cls:
            if member.value == value:
                return member
        raise ValueError(f"'{value}' is not a valid {cls.__name__} value")
