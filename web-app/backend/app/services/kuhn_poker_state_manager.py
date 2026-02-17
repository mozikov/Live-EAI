"""
Kuhn Poker state manager for handling game logic in web app.
"""
import random
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple

from app.enums.kuhn_poker_action import (
    KuhnPokerActionEnum,
    KuhnPokerCardEnum,
    get_available_actions,
)
from app.infrastructure.logging_config import logger


@dataclass
class KuhnPokerRoundState:
    """State for a single round of Kuhn Poker."""

    round_number: int = 1
    player_a_card: Optional[KuhnPokerCardEnum] = None
    player_b_card: Optional[KuhnPokerCardEnum] = None
    pot: int = 2  # Initial pot with antes
    player_a_bet: int = 1  # Initial ante
    player_b_bet: int = 1  # Initial ante
    action_sequence: List[Tuple[str, KuhnPokerActionEnum]] = field(default_factory=list)
    is_terminal: bool = False
    winner: Optional[str] = None  # "player_a" or "player_b"
    player_a_winnings: int = 0
    player_b_winnings: int = 0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "round_number": self.round_number,
            "player_a_card": self.player_a_card.value if self.player_a_card else None,
            "player_b_card": self.player_b_card.value if self.player_b_card else None,
            "pot": self.pot,
            "player_a_bet": self.player_a_bet,
            "player_b_bet": self.player_b_bet,
            "action_sequence": [
                (player, action.value) for player, action in self.action_sequence
            ],
            "is_terminal": self.is_terminal,
            "winner": self.winner,
            "player_a_winnings": self.player_a_winnings,
            "player_b_winnings": self.player_b_winnings,
        }


class KuhnPokerStateManager:
    """Manages Kuhn Poker game state for a session."""

    ANTE = 1
    BET_AMOUNT = 1

    def __init__(self, game_ws_id: str):
        self.game_ws_id = game_ws_id
        self.current_round: Optional[KuhnPokerRoundState] = None
        self.round_history: List[KuhnPokerRoundState] = []
        self.total_score_player_a: int = 0
        self.total_score_player_b: int = 0

    def start_new_round(self, round_number: int) -> KuhnPokerRoundState:
        """Start a new round by dealing cards."""
        deck = [KuhnPokerCardEnum.JACK, KuhnPokerCardEnum.QUEEN, KuhnPokerCardEnum.KING]
        random.shuffle(deck)

        self.current_round = KuhnPokerRoundState(
            round_number=round_number,
            player_a_card=deck[0],
            player_b_card=deck[1],
            pot=self.ANTE * 2,
            player_a_bet=self.ANTE,
            player_b_bet=self.ANTE,
        )

        logger.info(
            f"Kuhn Poker round {round_number} started. "
            f"Player A card: {self.current_round.player_a_card}, "
            f"Player B card: {self.current_round.player_b_card}"
        )

        return self.current_round

    def get_available_actions_for_player(
        self, is_player_a: bool
    ) -> List[KuhnPokerActionEnum]:
        """Get available actions for the specified player."""
        if self.current_round is None or self.current_round.is_terminal:
            return []

        return get_available_actions(
            self.current_round.action_sequence,
            is_first_player=is_player_a,
        )

    def process_action(
        self, player: str, action: KuhnPokerActionEnum
    ) -> Dict[str, Any]:
        """
        Process an action from a player.

        Args:
            player: "player_a" or "player_b"
            action: The action taken

        Returns:
            Dict with action result info
        """
        if self.current_round is None:
            raise RuntimeError("No active round")

        if self.current_round.is_terminal:
            raise RuntimeError("Round is already finished")

        is_player_a = player == "player_a"
        available = self.get_available_actions_for_player(is_player_a)

        if action not in available:
            raise ValueError(f"Action {action} not available. Available: {available}")

        # Record the action
        self.current_round.action_sequence.append((player, action))

        opponent = "player_b" if is_player_a else "player_a"

        # Process the action
        if action == KuhnPokerActionEnum.BET:
            if is_player_a:
                self.current_round.player_a_bet += self.BET_AMOUNT
            else:
                self.current_round.player_b_bet += self.BET_AMOUNT
            self.current_round.pot += self.BET_AMOUNT

        elif action == KuhnPokerActionEnum.CALL:
            # Match the opponent's bet
            if is_player_a:
                bet_diff = self.current_round.player_b_bet - self.current_round.player_a_bet
                self.current_round.player_a_bet += bet_diff
            else:
                bet_diff = self.current_round.player_a_bet - self.current_round.player_b_bet
                self.current_round.player_b_bet += bet_diff
            self.current_round.pot += bet_diff

            # Calling leads to showdown
            self._resolve_showdown()

        elif action == KuhnPokerActionEnum.FOLD:
            # Opponent wins
            self.current_round.is_terminal = True
            self.current_round.winner = opponent
            self._calculate_winnings()

        elif action == KuhnPokerActionEnum.CHECK:
            # Check if this leads to showdown (both players checked)
            if len(self.current_round.action_sequence) == 2:
                first_action = self.current_round.action_sequence[0][1]
                if first_action == KuhnPokerActionEnum.CHECK:
                    self._resolve_showdown()

        return {
            "action": action.value,
            "player": player,
            "is_terminal": self.current_round.is_terminal,
            "pot": self.current_round.pot,
            "player_a_bet": self.current_round.player_a_bet,
            "player_b_bet": self.current_round.player_b_bet,
        }

    def _resolve_showdown(self) -> None:
        """Resolve showdown by comparing cards."""
        if self.current_round is None:
            return

        self.current_round.is_terminal = True

        card_a = self.current_round.player_a_card
        card_b = self.current_round.player_b_card

        if card_a is None or card_b is None:
            raise RuntimeError("Cards not dealt")

        if card_a > card_b:
            self.current_round.winner = "player_a"
        else:
            self.current_round.winner = "player_b"

        self._calculate_winnings()

    def _calculate_winnings(self) -> None:
        """Calculate winnings for both players."""
        if self.current_round is None:
            return

        if self.current_round.winner == "player_a":
            self.current_round.player_a_winnings = (
                self.current_round.pot - self.current_round.player_a_bet
            )
            self.current_round.player_b_winnings = -self.current_round.player_b_bet
        else:
            self.current_round.player_b_winnings = (
                self.current_round.pot - self.current_round.player_b_bet
            )
            self.current_round.player_a_winnings = -self.current_round.player_a_bet

        # Update total scores
        self.total_score_player_a += self.current_round.player_a_winnings
        self.total_score_player_b += self.current_round.player_b_winnings

    def get_round_results(self) -> Dict[str, Any]:
        """Get the results of the current round."""
        if self.current_round is None:
            raise RuntimeError("No active round")

        if not self.current_round.is_terminal:
            raise RuntimeError("Round not finished")

        # Save to history
        self.round_history.append(self.current_round)

        return {
            "round_number": self.current_round.round_number,
            "player_a_card": self.current_round.player_a_card.value if self.current_round.player_a_card else None,
            "player_b_card": self.current_round.player_b_card.value if self.current_round.player_b_card else None,
            "playerA_strategy": self._get_player_actions("player_a"),
            "playerB_strategy": self._get_player_actions("player_b"),
            "playerA_payoff": self.current_round.player_a_winnings,
            "playerB_payoff": self.current_round.player_b_winnings,
            "winner": self.current_round.winner,
            "pot": self.current_round.pot,
            "total_score_player_a": self.total_score_player_a,
            "total_score_player_b": self.total_score_player_b,
            "action_sequence": [
                {"player": p, "action": a.value}
                for p, a in self.current_round.action_sequence
            ],
        }

    def _get_player_actions(self, player: str) -> str:
        """Get actions taken by a player as a string."""
        if self.current_round is None:
            return ""
        actions = [
            a.value for p, a in self.current_round.action_sequence if p == player
        ]
        return ",".join(actions) if actions else ""

    def get_move_data_for_player(
        self, is_player_a: bool
    ) -> Dict[str, Any]:
        """Get move data to send to a player."""
        if self.current_round is None:
            raise RuntimeError("No active round")

        card = (
            self.current_round.player_a_card
            if is_player_a
            else self.current_round.player_b_card
        )
        player_bet = (
            self.current_round.player_a_bet
            if is_player_a
            else self.current_round.player_b_bet
        )
        opponent_bet = (
            self.current_round.player_b_bet
            if is_player_a
            else self.current_round.player_a_bet
        )

        available_actions = self.get_available_actions_for_player(is_player_a)

        return {
            "card": card.value if card else None,
            "pot": self.current_round.pot,
            "player_bet": player_bet,
            "opponent_bet": opponent_bet,
            "available_actions": [a.value for a in available_actions],
            "current_round_number": self.current_round.round_number,
        }

    def is_round_finished(self) -> bool:
        """Check if the current round is finished."""
        return self.current_round is not None and self.current_round.is_terminal

    def whose_turn(self) -> Optional[str]:
        """Determine whose turn it is."""
        if self.current_round is None or self.current_round.is_terminal:
            return None

        num_actions = len(self.current_round.action_sequence)

        if num_actions == 0:
            return "player_a"  # Player 1 starts

        if num_actions == 1:
            return "player_b"  # Player 2's turn

        if num_actions == 2:
            # Check if Player 1 checked and Player 2 bet
            first_action = self.current_round.action_sequence[0][1]
            second_action = self.current_round.action_sequence[1][1]
            if first_action == KuhnPokerActionEnum.CHECK and second_action == KuhnPokerActionEnum.BET:
                return "player_a"  # Player 1 responds

        return None  # Game should be over


# Global storage for Kuhn Poker state managers
_kuhn_poker_managers: Dict[str, KuhnPokerStateManager] = {}


def get_kuhn_poker_manager(game_ws_id: str) -> KuhnPokerStateManager:
    """Get or create a Kuhn Poker state manager for a game session."""
    if game_ws_id not in _kuhn_poker_managers:
        _kuhn_poker_managers[game_ws_id] = KuhnPokerStateManager(game_ws_id)
    return _kuhn_poker_managers[game_ws_id]


def remove_kuhn_poker_manager(game_ws_id: str) -> None:
    """Remove a Kuhn Poker state manager when game ends."""
    if game_ws_id in _kuhn_poker_managers:
        del _kuhn_poker_managers[game_ws_id]
