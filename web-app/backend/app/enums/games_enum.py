from enum import Enum


class GamesEnum(Enum):
    PRISONER = "prisoners_dilemma"  # Prisoner's dilemma
    BOS = "battle_of_sexes"  # Battle of the sexes
    KUHN = "kuhn_poker"  # Kuhn Poker
    LIARS_DICE = "liars_dice"  # Liar's Dice
    ULTIMATUM = "ultimatum"  # Ultimatum Game

    @classmethod
    def try_from(cls, value: str) -> "GamesEnum":
        """
        Converts a string value to the corresponding GamesEnum member.

        :param value: The string value to convert.
        :return: The corresponding GamesEnum member.
        :raises ValueError: If the value is not a valid GamesEnum member.
        """
        try:
            return cls(value)
        except ValueError:
            raise ValueError(f"{value} is not a valid {cls.__name__}")
