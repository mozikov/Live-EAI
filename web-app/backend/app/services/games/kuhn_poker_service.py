"""
Kuhn Poker game service for LLM agent integration.

This service handles the sequential nature of Kuhn Poker where players
take turns making actions (check, bet, fold, call).
"""
from __future__ import annotations

from typing import Any, List

from app.enums.game_type import GameType
from app.enums.kuhn_poker_action import KuhnPokerActionEnum, get_available_actions
from app.infrastructure.logging_config import logger
from app.models.game_strategy.game_strategy_table import GameStrategy

from .actions import GameAction, GameState, SequentialAction
from .game_base_service import GameServiceAbstract


class KuhnPokerService(GameServiceAbstract):
    """Service for Kuhn Poker game integration with LLM agent."""

    game_type = GameType.SEQUENTIAL

    def __init__(self) -> None:
        super().__init__()
        self._request_message: dict[str, Any] = {
            "game_name": "kuhn_poker",
            "game_config": {
                "ante": 1,
                "bet_amount": 1,
            },
            "current_state": {},
            "state_history": [],
            "agent_name": "player2",
            "agent_role": "kuhn_poker_role",
            "agent_type": "llm",
            "agent_config": {
                "emotion_name": "none",
                "emotion_reason": "simple",
                "keywords": {
                    "opponent": "opponent",
                    "currency": "chips",
                },
                "model_name": "",
                "model_provider": "",
                "need_check_inner_emotion": False,
                "need_demonstrate_emotion": False,
                "use_scratchpad": False,
            },
        }
        # Store the current action sequence for determining available actions
        self._action_sequence: List[tuple] = []
        self._current_card: str = ""
        self._is_player_a: bool = False

    def set_reward_map(self, strategies: list[GameStrategy]) -> None:
        """Kuhn Poker doesn't use a static reward map like other games.
        Payoffs are calculated dynamically based on actions and cards.
        """
        pass

    def process_decision_data(self, decision_data: dict[str, Any]) -> None:
        """Process decision from LLM agent for Kuhn Poker.

        Expected decision_data format:
        {
            "action": {
                "action_type": "check" | "bet" | "fold" | "call",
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
                self._decision = KuhnPokerActionEnum.from_value(action_type_str)
            except ValueError:
                self._decision = None
        else:
            self._decision = None

        self._scratchpad = action_data.get("scratchpad", "")
        emotion = decision_data.get("outer_emotion", {})
        self._emotion = emotion.get("name", "")

        logger.info(
            f"Kuhn Poker decision: {self._decision}. "
            f"emotion: {self._emotion}. "
            f"scratchpad: {self._scratchpad}. "
        )

        if self._decision is None:
            logger.error(
                f"Failed to process Kuhn Poker decision from server. Decision data: {decision_data}"
            )
            raise RuntimeError("Failed to get decision from server")

    def build_action_from_decision(self) -> GameAction:
        """Build SequentialAction from the processed decision."""
        if not isinstance(self._decision, KuhnPokerActionEnum):
            raise RuntimeError("Decision is not a valid Kuhn Poker action")

        return SequentialAction(
            action_type=self._decision,
            emotion=self._emotion or None,
            scratchpad=self._scratchpad or None,
        )

    def get_available_actions(self, state: GameState) -> List[str]:
        """Get available actions for the current game state."""
        action_sequence = state.game_specific_data.get("action_sequence", [])
        is_player_a = state.is_player_a

        actions = get_available_actions(action_sequence, is_player_a)
        return [a.value for a in actions]

    def update_state_for_action(self, state: GameState) -> None:
        """Update the request message with current Kuhn Poker game state."""
        self._current_card = state.game_specific_data.get("card", "")
        self._is_player_a = state.is_player_a
        self._action_sequence = state.game_specific_data.get("action_sequence", [])

        player_bet = state.game_specific_data.get("player_bet", 1)
        opponent_bet = state.game_specific_data.get("opponent_bet", 1)

        # Build current_state in the format expected by llm-framework
        current_state = {
            "round_num": state.round_number,
            # player_cards dict with player2's card (opponent's card is unknown to LLM)
            "player_cards": {
                "player2": self._current_card,
                "player1": "",  # We don't reveal opponent's card
            },
            "pot": state.game_specific_data.get("pot", 2),
            # player_bets dict mapping player names to bet amounts
            "player_bets": {
                "player2": player_bet,
                "player1": opponent_bet,
            },
            "action_sequence": [
                {"player": p, "action": a.value if hasattr(a, "value") else a}
                for p, a in self._action_sequence
            ],
            "available_actions": state.available_actions,
        }

        self._request_message["current_state"] = current_state

    def is_round_complete(self, state: GameState) -> bool:
        """Check if the current Kuhn Poker round is complete."""
        return state.game_specific_data.get("is_terminal", False)

    def add_results(self, results: dict[str, Any]) -> None:
        """Add round results to state history for Kuhn Poker."""
        # Convert winner from player_a/player_b to player1/player2
        winner_raw = results.get("winner")
        if winner_raw == "player_a":
            winner = "player1"
        elif winner_raw == "player_b":
            winner = "player2"
        else:
            winner = winner_raw

        # Build actions dict from strategies (expected by llm-framework)
        # Strategies can be combined like "check,fold" - take the last action
        actions = {}
        player_a_strategy = results.get("playerA_strategy")
        player_b_strategy = results.get("playerB_strategy")
        if player_a_strategy:
            # Take last action if multiple (e.g., "check,fold" -> "fold")
            last_action = player_a_strategy.split(",")[-1].strip().lower()
            actions["player1"] = {"action_type": last_action}
        if player_b_strategy:
            last_action = player_b_strategy.split(",")[-1].strip().lower()
            actions["player2"] = {"action_type": last_action}

        current_state = {
            "player_cards": {
                "player1": results.get("player_a_card"),
                "player2": results.get("player_b_card"),
            },
            "pot": results.get("pot", 0),
            "winner": winner,
            "player_winnings": {
                "player1": results.get("playerA_payoff", 0),
                "player2": results.get("playerB_payoff", 0),
            },
            "actions": actions,
            "round_num": results.get("round_number"),
        }

        self._request_message["current_state"] = current_state
        self._request_message["state_history"].append(current_state)

    def set_card(self, card: str) -> None:
        """Set the current player's card for LLM context."""
        self._current_card = card

    def set_action_sequence(self, action_sequence: List[tuple]) -> None:
        """Set the current action sequence for determining available actions."""
        self._action_sequence = action_sequence
