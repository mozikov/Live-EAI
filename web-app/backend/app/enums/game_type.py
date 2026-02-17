"""
Game type enumeration for distinguishing between different game mechanics.
"""
import enum


class GameType(str, enum.Enum):
    """
    Type of game based on turn structure.

    SIMULTANEOUS: Both players make moves at the same time (e.g., Prisoner's Dilemma)
    SEQUENTIAL: Players take turns, possibly multiple times per round (e.g., Kuhn Poker)
    """
    SIMULTANEOUS = "simultaneous"
    SEQUENTIAL = "sequential"
