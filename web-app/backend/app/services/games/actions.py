"""
Action types for different games.

This module provides a unified action interface for all game types,
allowing both simultaneous games (Cooperate/Defect) and sequential games
(Check/Bet/Fold/Call) to use the same agent infrastructure.
"""
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, List, Optional

from app.enums.kuhn_poker_action import KuhnPokerActionEnum
from app.enums.strategy_enum import StrategyEnum
from app.enums.ultimatum_action import UltimatumResponseEnum
from app.services.liars_dice_state_manager import LiarsDiceActionEnum


class GameAction(ABC):
    """Base class for all game actions."""

    @abstractmethod
    def to_dict(self) -> dict[str, Any]:
        """Convert action to dictionary for logging/serialization."""
        pass

    @abstractmethod
    def __str__(self) -> str:
        pass


@dataclass
class SimultaneousAction(GameAction):
    """
    Action for simultaneous games (Prisoner's Dilemma, Battle of Sexes).
    Maps to Cooperate/Defect strategy.
    """
    cooperate: bool
    emotion: Optional[str] = None
    scratchpad: Optional[str] = None

    def to_strategy(self) -> StrategyEnum:
        return StrategyEnum.COOPERATE if self.cooperate else StrategyEnum.DEFECT

    def to_dict(self) -> dict[str, Any]:
        return {
            "cooperate": self.cooperate,
            "strategy": self.to_strategy().value,
            "emotion": self.emotion,
            "scratchpad": self.scratchpad,
        }

    def __str__(self) -> str:
        return f"SimultaneousAction({self.to_strategy().value})"


@dataclass
class SequentialAction(GameAction):
    """
    Action for sequential games (Kuhn Poker).
    """
    action_type: KuhnPokerActionEnum
    emotion: Optional[str] = None
    scratchpad: Optional[str] = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "action_type": self.action_type.value,
            "emotion": self.emotion,
            "scratchpad": self.scratchpad,
        }

    def __str__(self) -> str:
        return f"SequentialAction({self.action_type.value})"


@dataclass
class LiarsDiceAction(GameAction):
    """
    Action for Liar's Dice game.
    Can be either a bid (quantity, face_value) or a challenge.
    """
    action_type: LiarsDiceActionEnum
    quantity: Optional[int] = None  # For bids
    face_value: Optional[int] = None  # For bids
    emotion: Optional[str] = None
    scratchpad: Optional[str] = None

    def to_dict(self) -> dict[str, Any]:
        result = {
            "action_type": self.action_type.value,
            "emotion": self.emotion,
            "scratchpad": self.scratchpad,
        }
        if self.action_type == LiarsDiceActionEnum.BID:
            result["quantity"] = self.quantity
            result["face_value"] = self.face_value
        return result

    def __str__(self) -> str:
        if self.action_type == LiarsDiceActionEnum.BID:
            return f"LiarsDiceAction(bid: {self.quantity}x{self.face_value})"
        return f"LiarsDiceAction({self.action_type.value})"


@dataclass
class UltimatumProposalAction(GameAction):
    """
    Action for Ultimatum game proposer.
    Specifies how to split the total sum.
    """
    amount_to_keep: int
    amount_to_give: int
    emotion: Optional[str] = None
    scratchpad: Optional[str] = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "action_type": "propose",
            "amount_to_keep": self.amount_to_keep,
            "amount_to_give": self.amount_to_give,
            "emotion": self.emotion,
            "scratchpad": self.scratchpad,
        }

    def __str__(self) -> str:
        return f"UltimatumProposalAction(keep: {self.amount_to_keep}, give: {self.amount_to_give})"


@dataclass
class UltimatumResponseAction(GameAction):
    """
    Action for Ultimatum game responder.
    Accept or reject the proposal.
    """
    response: UltimatumResponseEnum
    emotion: Optional[str] = None
    scratchpad: Optional[str] = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "action_type": "respond",
            "response": self.response.value,
            "emotion": self.emotion,
            "scratchpad": self.scratchpad,
        }

    def __str__(self) -> str:
        return f"UltimatumResponseAction({self.response.value})"


@dataclass
class GameState:
    """
    Unified game state that can represent any game's current state.
    """
    round_number: int
    player_position: str  # "player_a" or "player_b"
    is_player_a: bool
    game_specific_data: dict[str, Any]

    # For sequential games
    available_actions: Optional[List[str]] = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "round_number": self.round_number,
            "player_position": self.player_position,
            "is_player_a": self.is_player_a,
            "available_actions": self.available_actions,
            **self.game_specific_data,
        }
