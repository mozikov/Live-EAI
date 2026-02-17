"""
Liar's Dice game service for LLM agent integration.

This service handles the sequential nature of Liar's Dice where players
take turns making bids or challenging the current bid.
"""
from __future__ import annotations

from typing import Any, List

from app.enums.game_type import GameType
from app.infrastructure.logging_config import logger
from app.models.game_strategy.game_strategy_table import GameStrategy
from app.services.liars_dice_state_manager import LiarsDiceActionEnum

from .actions import GameAction, GameState, LiarsDiceAction
from .game_base_service import GameServiceAbstract


class LiarsDiceService(GameServiceAbstract):
    """Service for Liar's Dice game integration with LLM agent."""

    game_type = GameType.SEQUENTIAL

    def __init__(self) -> None:
        super().__init__()
        self._request_message: dict[str, Any] = {
            "game_name": "liars_dice",
            "game_config": {
                "n_dice_per_player": 2,
                "wild_face_value": 6,
            },
            "current_state": {},
            "state_history": [],
            "agent_name": "player2",
            "agent_role": "liars_dice_role",
            "agent_type": "llm",
            "agent_config": {
                "emotion_name": "none",
                "emotion_reason": "simple",
                "keywords": {
                    "opponent": "opponent",
                    "coplayer": "opponent",
                },
                "model_name": "",
                "model_provider": "",
                "need_check_inner_emotion": False,
                "need_demonstrate_emotion": False,
                "use_scratchpad": False,
            },
        }
        # Store current player's dice
        self._player_dice: List[int] = []
        self._is_player_a: bool = False
        self._current_bid: tuple[int, int] | None = None

    def set_reward_map(self, strategies: list[GameStrategy]) -> None:
        """Liar's Dice doesn't use a static reward map.
        Payoffs are calculated dynamically based on challenge results.
        """
        pass

    def process_decision_data(self, decision_data: dict[str, Any]) -> None:
        """Process decision from LLM agent for Liar's Dice.

        Expected decision_data format:
        {
            "action": {
                "action_type": "bid" | "challenge",
                "quantity": 2,  # for bid
                "face_value": 3,  # for bid
                "scratchpad": "reasoning..."
            },
            "inner_emotion": {"name": "...", "reason": "..."},
            "outer_emotion": {"name": "...", "reason": "..."}
        }
        """
        action_data = decision_data.get("action", {})
        action_type_str = action_data.get("action_type")

        if action_type_str:
            try:
                self._decision = {
                    "action_type": LiarsDiceActionEnum(action_type_str),
                    "quantity": action_data.get("quantity"),
                    "face_value": action_data.get("face_value"),
                }
            except ValueError:
                self._decision = None
        else:
            self._decision = None

        self._scratchpad = action_data.get("scratchpad", "")
        emotion = decision_data.get("outer_emotion", {})
        self._emotion = emotion.get("name", "")

        logger.info(
            f"Liar's Dice decision: {self._decision}. "
            f"emotion: {self._emotion}. "
            f"scratchpad: {self._scratchpad}. "
        )

        if self._decision is None:
            logger.error(
                f"Failed to process Liar's Dice decision from server. "
                f"Decision data: {decision_data}"
            )
            raise RuntimeError("Failed to get decision from server")

    def build_action_from_decision(self) -> GameAction:
        """Build LiarsDiceAction from the processed decision."""
        if not isinstance(self._decision, dict):
            raise RuntimeError("Decision is not valid for Liar's Dice")

        action_type = self._decision.get("action_type")
        if not isinstance(action_type, LiarsDiceActionEnum):
            raise RuntimeError("Invalid action type for Liar's Dice")

        return LiarsDiceAction(
            action_type=action_type,
            quantity=self._decision.get("quantity"),
            face_value=self._decision.get("face_value"),
            emotion=self._emotion or None,
            scratchpad=self._scratchpad or None,
        )

    def get_available_actions(self, state: GameState) -> List[str]:
        """Get available actions for the current game state."""
        current_bid = state.game_specific_data.get("current_bid")

        if current_bid is None:
            # First move - only bid is available
            return [LiarsDiceActionEnum.BID.value]

        # After a bid, player can bid higher or challenge
        return [LiarsDiceActionEnum.BID.value, LiarsDiceActionEnum.CHALLENGE.value]

    def update_state_for_action(self, state: GameState) -> None:
        """Update the request message with current Liar's Dice game state."""
        self._player_dice = state.game_specific_data.get("player_dice", [])
        self._is_player_a = state.is_player_a
        self._current_bid = state.game_specific_data.get("current_bid")

        player_name = "player1" if state.is_player_a else "player2"
        opponent_name = "player2" if state.is_player_a else "player1"

        player_dice_count = state.game_specific_data.get("player_dice_count", 2)
        opponent_dice_count = state.game_specific_data.get("opponent_dice_count", 2)

        # Build current_state in the format expected by llm-framework
        current_state = {
            "round_num": state.round_number,
            "player_dice": {
                player_name: self._player_dice,
                opponent_name: [],  # Opponent's dice are hidden
            },
            "player_dice_count": {
                "player1": player_dice_count if state.is_player_a else opponent_dice_count,
                "player2": opponent_dice_count if state.is_player_a else player_dice_count,
            },
            "current_bid": self._current_bid,
            "bidder": state.game_specific_data.get("bidder"),
            "available_actions": state.available_actions,
        }

        self._request_message["current_state"] = current_state

    def is_round_complete(self, state: GameState) -> bool:
        """Check if the current Liar's Dice round is complete."""
        return state.game_specific_data.get("is_terminal", False)

    def add_results(self, results: dict[str, Any]) -> None:
        """Add round results to state history for Liar's Dice."""
        challenge_result = results.get("challenge_result", {})

        # Convert winner from player_a/player_b to player1/player2
        winner_raw = challenge_result.get("winner")
        if winner_raw == "player_a":
            winner = "player1"
        elif winner_raw == "player_b":
            winner = "player2"
        else:
            winner = winner_raw

        loser_raw = challenge_result.get("loser")
        if loser_raw == "player_a":
            loser = "player1"
        elif loser_raw == "player_b":
            loser = "player2"
        else:
            loser = loser_raw

        current_state = {
            "round_num": results.get("round_number"),
            "challenge_result": {
                "actual_count": challenge_result.get("actual_count"),
                "bid_quantity": challenge_result.get("bid_quantity"),
                "bid_face_value": challenge_result.get("bid_face_value"),
                "winner": winner,
                "loser": loser,
                "all_dice": challenge_result.get("all_dice", []),
                "player_a_dice": challenge_result.get("player_a_dice", []),
                "player_b_dice": challenge_result.get("player_b_dice", []),
            },
            "player_dice_count": {
                "player1": results.get("total_dice_player_a", 0),
                "player2": results.get("total_dice_player_b", 0),
            },
            "is_game_over": results.get("is_game_over", False),
        }

        self._request_message["current_state"] = current_state
        self._request_message["state_history"].append(current_state)

    def set_player_dice(self, dice: List[int]) -> None:
        """Set the current player's dice for LLM context."""
        self._player_dice = dice

    def set_current_bid(self, bid: tuple[int, int] | None) -> None:
        """Set the current bid for determining available actions."""
        self._current_bid = bid
