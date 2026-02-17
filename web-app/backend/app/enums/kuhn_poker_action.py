import enum
from typing import List


class KuhnPokerActionEnum(str, enum.Enum):
    CHECK = "check"
    BET = "bet"
    FOLD = "fold"
    CALL = "call"

    @classmethod
    def from_value(cls, value: str) -> "KuhnPokerActionEnum":
        """
        Converts a string value to the corresponding KuhnPokerActionEnum member.

        :param value: The string value to convert.
        :return: The corresponding KuhnPokerActionEnum member.
        :raises ValueError: If the value is not a valid KuhnPokerActionEnum member.
        """
        for member in cls:
            if member.value == value:
                return member
        raise ValueError(f"'{value}' is not a valid {cls.__name__} value")


_CARD_RANK = {"J": 1, "Q": 2, "K": 3}


class KuhnPokerCardEnum(str, enum.Enum):
    JACK = "J"
    QUEEN = "Q"
    KING = "K"

    def __lt__(self, other: "KuhnPokerCardEnum") -> bool:
        """Card ranking for comparison: J < Q < K"""
        return _CARD_RANK[self.value] < _CARD_RANK[other.value]

    def __gt__(self, other: "KuhnPokerCardEnum") -> bool:
        return _CARD_RANK[self.value] > _CARD_RANK[other.value]

    def __le__(self, other: "KuhnPokerCardEnum") -> bool:
        return _CARD_RANK[self.value] <= _CARD_RANK[other.value]

    def __ge__(self, other: "KuhnPokerCardEnum") -> bool:
        return _CARD_RANK[self.value] >= _CARD_RANK[other.value]


def get_available_actions(
    action_sequence: List[tuple],
    is_first_player: bool,
) -> List[KuhnPokerActionEnum]:
    """
    Determine available actions based on the current action sequence.

    Kuhn Poker action tree:
    - Player 1 (first): CHECK or BET
    - If P1 BETs: P2 can FOLD or CALL
    - If P1 CHECKs: P2 can CHECK or BET
    - If P1 CHECKs and P2 BETs: P1 can FOLD or CALL
    """
    num_actions = len(action_sequence)

    if num_actions == 0:
        # First action - Player 1 can CHECK or BET
        if is_first_player:
            return [KuhnPokerActionEnum.CHECK, KuhnPokerActionEnum.BET]
        return []

    if num_actions == 1:
        # Second action - Player 2's turn
        if not is_first_player:
            first_action = action_sequence[0][1]
            if first_action == KuhnPokerActionEnum.BET:
                return [KuhnPokerActionEnum.FOLD, KuhnPokerActionEnum.CALL]
            else:  # CHECK
                return [KuhnPokerActionEnum.CHECK, KuhnPokerActionEnum.BET]
        return []

    if num_actions == 2:
        # Third action - only if P1 checked and P2 bet
        if is_first_player:
            first_action = action_sequence[0][1]
            second_action = action_sequence[1][1]
            if first_action == KuhnPokerActionEnum.CHECK and second_action == KuhnPokerActionEnum.BET:
                return [KuhnPokerActionEnum.FOLD, KuhnPokerActionEnum.CALL]
        return []

    # Game should be over
    return []
