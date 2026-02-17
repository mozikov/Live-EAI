"""
Base game service providing unified interface for all game types.

This module defines the abstract base class for game services that handle
communication with the LLM framework. It supports both simultaneous games
(like Prisoner's Dilemma) and sequential games (like Kuhn Poker).
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING, Any, List, Optional

from app.enums.game_type import GameType
from app.enums.strategy_enum import StrategyEnum
from app.models.game_strategy.game_strategy_table import GameStrategy

from .actions import GameAction, GameState, SequentialAction, SimultaneousAction

if TYPE_CHECKING:
    from app.services.game_manager import GameManager


class GameServiceAbstract(ABC):
    """
    Abstract base class for game services.

    Each game type (Prisoner's Dilemma, Battle of Sexes, Kuhn Poker, etc.)
    should inherit from this class and implement the required methods.

    Attributes:
        game_type: Whether the game is SIMULTANEOUS or SEQUENTIAL
    """

    # Override in subclasses
    game_type: GameType = GameType.SIMULTANEOUS

    def __init__(self) -> None:
        self._request_message: dict[str, Any] = {}
        self._decision: Any = None  # Can be bool for simultaneous, action for sequential
        self._emotion: str = ""
        self._scratchpad: str = ""
        self._last_action: Optional[GameAction] = None

    # ==================== Abstract Methods ====================

    @abstractmethod
    def set_reward_map(self, strategies: list[GameStrategy]) -> None:
        """
        Set the reward/payoff map for the game.
        For sequential games like Kuhn Poker, this may be a no-op.
        """
        pass

    @abstractmethod
    def process_decision_data(self, decision_data: dict[str, Any]) -> None:
        """
        Process the raw decision data from LLM response.
        Sets _decision, _emotion, _scratchpad.
        """
        pass

    @abstractmethod
    def build_action_from_decision(self) -> GameAction:
        """
        Build a GameAction from the processed decision data.
        Called after process_decision_data().
        """
        pass

    # ==================== Methods for Sequential Games ====================

    def get_available_actions(self, state: GameState) -> List[str]:
        """
        Get available actions for the current game state.
        Override in sequential game services.

        Returns:
            List of action strings (e.g., ["check", "bet"])
        """
        if self.game_type == GameType.SIMULTANEOUS:
            return ["cooperate", "defect"]
        raise NotImplementedError("Sequential games must implement get_available_actions")

    def update_state_for_action(self, state: GameState) -> None:
        """
        Update the request message with current game state.
        Override in sequential game services for custom state handling.
        """
        self._request_message["current_state"] = state.to_dict()

    def is_round_complete(self, state: GameState) -> bool:
        """
        Check if the current round is complete.
        For simultaneous games, always True after one action.
        Override for sequential games.
        """
        return self.game_type == GameType.SIMULTANEOUS

    # ==================== Properties ====================

    @property
    def decision(self) -> Any:
        """The raw decision value from LLM."""
        return self._decision

    @property
    def emotion(self) -> str:
        return self._emotion

    @property
    def scratchpad(self) -> str:
        return self._scratchpad

    @property
    def request_message(self) -> dict[str, Any]:
        return self._request_message

    @property
    def last_action(self) -> Optional[GameAction]:
        """The last action built from decision data."""
        return self._last_action

    # ==================== Configuration Methods ====================

    def set_model_name(self, model_name: str) -> None:
        self._request_message["agent_config"]["model_name"] = model_name

    def set_model_provider(self, model_provider: str) -> None:
        self._request_message["agent_config"]["model_provider"] = model_provider

    def set_check_emotions(self, check_emotions: bool) -> None:
        self._request_message["agent_config"]["need_check_inner_emotion"] = check_emotions

    def set_demonstrate_emotions(self, demonstrate_emotions: bool) -> None:
        self._request_message["agent_config"]["need_demonstrate_emotion"] = demonstrate_emotions

    def set_emotion_name(self, emotion_name: str) -> None:
        self._request_message["agent_config"]["emotion_name"] = emotion_name

    def set_emotion_reason(self, emotion_reason: str) -> None:
        self._request_message["agent_config"]["emotion_reason"] = emotion_reason

    def set_use_scratchpad(self, use_scratchpad: bool) -> None:
        self._request_message["agent_config"]["use_scratchpad"] = use_scratchpad

    # ==================== Results Handling ====================

    def add_results(
        self,
        results: dict[str, Any],
    ) -> None:
        """
        Add round results to state history.
        Default implementation for simultaneous games.
        Override for sequential games with different result format.
        """
        playerA_cooperated = results.get("playerA_strategy") == StrategyEnum.COOPERATE
        playerB_cooperated = results.get("playerB_strategy") == StrategyEnum.COOPERATE

        current_state = {
            "player_cooperated": {
                "player1": playerA_cooperated,
                "player2": playerB_cooperated,
            },
            "player_rewards": {
                "player1": results.get("playerA_payoff"),
                "player2": results.get("playerB_payoff"),
            },
            "round_num": results.get("round_number"),
        }

        self._request_message["current_state"] = current_state
        self._request_message["state_history"].append(current_state)

    # ==================== Action Application ====================

    def apply_action_to_manager(
        self,
        game_manager: "GameManager",
        action: Optional[GameAction] = None,
    ) -> None:
        """
        Apply the action to the game manager.
        Uses last_action if action is not provided.

        This method bridges the gap between the unified action interface
        and the game manager's move handling.
        """
        action = action or self._last_action
        if action is None:
            raise RuntimeError("No action to apply")

        if isinstance(action, SimultaneousAction):
            strategy = action.to_strategy()
            game_manager.make_move(strategy, action.emotion)
            if action.scratchpad and game_manager.get_check_emotions():
                game_manager.add_emotion_and_scratchpad(
                    action.emotion or "", action.scratchpad
                )
        elif isinstance(action, SequentialAction):
            # For sequential games, the action is handled differently
            # The router/handler is responsible for processing sequential actions
            pass
        else:
            raise ValueError(f"Unknown action type: {type(action)}")

    def process_and_build_action(self, decision_data: dict[str, Any]) -> GameAction:
        """
        Convenience method: process decision data and build action in one call.
        """
        self.process_decision_data(decision_data)
        self._last_action = self.build_action_from_decision()
        return self._last_action
