"""
Liar's Dice state manager for handling game logic in web app.
"""
import random
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple

from app.infrastructure.logging_config import logger


class LiarsDiceActionEnum(str, Enum):
    """Available actions in Liar's Dice"""
    BID = "bid"
    CHALLENGE = "challenge"


@dataclass
class LiarsDiceRoundState:
    """State for a single round of Liar's Dice."""

    round_number: int = 1
    player_a_dice: List[int] = field(default_factory=list)
    player_b_dice: List[int] = field(default_factory=list)
    player_a_dice_count: int = 2
    player_b_dice_count: int = 2
    current_bid: Optional[Tuple[int, int]] = None  # (quantity, face_value)
    bidder: Optional[str] = None  # "player_a" or "player_b"
    challenger: Optional[str] = None  # "player_a" or "player_b"
    is_terminal: bool = False
    winner: Optional[str] = None
    loser: Optional[str] = None
    challenge_result: Optional[Dict[str, Any]] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "round_number": self.round_number,
            "player_a_dice": self.player_a_dice,
            "player_b_dice": self.player_b_dice,
            "player_a_dice_count": self.player_a_dice_count,
            "player_b_dice_count": self.player_b_dice_count,
            "current_bid": {
                "quantity": self.current_bid[0],
                "face_value": self.current_bid[1],
            } if self.current_bid else None,
            "bidder": self.bidder,
            "challenger": self.challenger,
            "is_terminal": self.is_terminal,
            "winner": self.winner,
            "loser": self.loser,
            "challenge_result": self.challenge_result,
        }


class LiarsDiceStateManager:
    """Manages Liar's Dice game state for a session."""

    WILD_FACE_VALUE = 6  # 6 is wild (matches any face value)
    DEFAULT_DICE_COUNT = 2

    def __init__(self, game_ws_id: str):
        self.game_ws_id = game_ws_id
        self.current_round: Optional[LiarsDiceRoundState] = None
        self.round_history: List[LiarsDiceRoundState] = []
        # Track total dice counts across rounds
        self.total_dice_player_a: int = self.DEFAULT_DICE_COUNT
        self.total_dice_player_b: int = self.DEFAULT_DICE_COUNT

    def roll_dice(self, count: int) -> List[int]:
        """Roll specified number of dice."""
        return [random.randint(1, 6) for _ in range(count)]

    def start_new_round(self, round_number: int) -> LiarsDiceRoundState:
        """Start a new round by rolling dice for both players."""
        # Roll dice based on current dice counts
        player_a_dice = self.roll_dice(self.total_dice_player_a)
        player_b_dice = self.roll_dice(self.total_dice_player_b)

        self.current_round = LiarsDiceRoundState(
            round_number=round_number,
            player_a_dice=player_a_dice,
            player_b_dice=player_b_dice,
            player_a_dice_count=self.total_dice_player_a,
            player_b_dice_count=self.total_dice_player_b,
        )

        logger.info(
            f"Liar's Dice round {round_number} started. "
            f"Player A dice: {self.current_round.player_a_dice}, "
            f"Player B dice: {self.current_round.player_b_dice}"
        )

        return self.current_round

    def get_available_actions_for_player(
        self, is_player_a: bool
    ) -> List[LiarsDiceActionEnum]:
        """Get available actions for the specified player."""
        if self.current_round is None or self.current_round.is_terminal:
            return []

        # If no bid yet, only BID is available
        if self.current_round.current_bid is None:
            return [LiarsDiceActionEnum.BID]

        # After a bid, player can BID (higher) or CHALLENGE
        return [LiarsDiceActionEnum.BID, LiarsDiceActionEnum.CHALLENGE]

    def validate_bid(self, quantity: int, face_value: int) -> bool:
        """
        Validate that the new bid is higher than the current bid.
        A bid is higher if:
        - quantity is greater, OR
        - quantity is the same and face_value is greater
        """
        if face_value < 1 or face_value > 6:
            return False
        if quantity < 1:
            return False

        if self.current_round is None:
            return False

        if self.current_round.current_bid is None:
            return True

        current_qty, current_face = self.current_round.current_bid

        if quantity > current_qty:
            return True
        if quantity == current_qty and face_value > current_face:
            return True

        return False

    def process_bid(
        self, player: str, quantity: int, face_value: int
    ) -> Dict[str, Any]:
        """
        Process a bid action from a player.

        Args:
            player: "player_a" or "player_b"
            quantity: Number of dice being bid
            face_value: Face value being bid (1-6)

        Returns:
            Dict with action result info
        """
        if self.current_round is None:
            raise RuntimeError("No active round")

        if self.current_round.is_terminal:
            raise RuntimeError("Round is already finished")

        if not self.validate_bid(quantity, face_value):
            raise ValueError(
                f"Invalid bid: {quantity}x{face_value}. "
                f"Must be higher than current bid: {self.current_round.current_bid}"
            )

        # Record the bid
        self.current_round.current_bid = (quantity, face_value)
        self.current_round.bidder = player

        logger.info(
            f"Liar's Dice bid: {player} bids {quantity}x{face_value}"
        )

        return {
            "action": "bid",
            "player": player,
            "quantity": quantity,
            "face_value": face_value,
            "is_terminal": False,
        }

    def process_challenge(self, player: str) -> Dict[str, Any]:
        """
        Process a challenge action from a player.

        Args:
            player: "player_a" or "player_b" (the challenger)

        Returns:
            Dict with challenge result info
        """
        if self.current_round is None:
            raise RuntimeError("No active round")

        if self.current_round.is_terminal:
            raise RuntimeError("Round is already finished")

        if self.current_round.current_bid is None:
            raise ValueError("Cannot challenge without a bid")

        # Record the challenger
        self.current_round.challenger = player
        self.current_round.is_terminal = True

        # Resolve the challenge
        self._resolve_challenge()

        logger.info(
            f"Liar's Dice challenge: {player} challenges. "
            f"Result: {self.current_round.challenge_result}"
        )

        return {
            "action": "challenge",
            "player": player,
            "is_terminal": True,
            "challenge_result": self.current_round.challenge_result,
        }

    def _resolve_challenge(self) -> None:
        """Resolve a challenge by counting dice and determining winner/loser."""
        if self.current_round is None:
            return

        bid_quantity, bid_face_value = self.current_round.current_bid  # type: ignore
        bidder = self.current_round.bidder
        challenger = self.current_round.challenger

        # Count all dice that match the bid (including wilds)
        all_dice = self.current_round.player_a_dice + self.current_round.player_b_dice
        actual_count = sum(
            1 for die in all_dice
            if die == bid_face_value or die == self.WILD_FACE_VALUE
        )

        # Determine winner and loser
        if actual_count >= bid_quantity:
            # Bid was correct - bidder wins, challenger loses
            winner = bidder
            loser = challenger
        else:
            # Bid was incorrect - challenger wins, bidder loses
            winner = challenger
            loser = bidder

        self.current_round.winner = winner
        self.current_round.loser = loser

        # Update dice counts (loser loses one die)
        if loser == "player_a":
            self.total_dice_player_a = max(0, self.total_dice_player_a - 1)
        else:
            self.total_dice_player_b = max(0, self.total_dice_player_b - 1)

        # Store challenge result
        self.current_round.challenge_result = {
            "actual_count": actual_count,
            "bid_quantity": bid_quantity,
            "bid_face_value": bid_face_value,
            "winner": winner,
            "loser": loser,
            "all_dice": all_dice,
            "player_a_dice": self.current_round.player_a_dice,
            "player_b_dice": self.current_round.player_b_dice,
        }

    def is_round_finished(self) -> bool:
        """Check if the current round is finished."""
        return self.current_round is not None and self.current_round.is_terminal

    def is_game_over(self) -> bool:
        """Check if the game is over (someone has 0 dice)."""
        return self.total_dice_player_a == 0 or self.total_dice_player_b == 0

    def whose_turn(self) -> Optional[str]:
        """Determine whose turn it is."""
        if self.current_round is None or self.current_round.is_terminal:
            return None

        # If no bid yet, player_a starts
        if self.current_round.current_bid is None:
            return "player_a"

        # After a bid, the other player's turn
        if self.current_round.bidder == "player_a":
            return "player_b"
        else:
            return "player_a"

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
            "player_a_dice": self.current_round.player_a_dice,
            "player_b_dice": self.current_round.player_b_dice,
            "challenge_result": self.current_round.challenge_result,
            "winner": self.current_round.winner,
            "loser": self.current_round.loser,
            "total_dice_player_a": self.total_dice_player_a,
            "total_dice_player_b": self.total_dice_player_b,
            "is_game_over": self.is_game_over(),
        }

    def get_move_data_for_player(self, is_player_a: bool) -> Dict[str, Any]:
        """Get move data to send to a player."""
        if self.current_round is None:
            raise RuntimeError("No active round")

        player_dice = (
            self.current_round.player_a_dice
            if is_player_a
            else self.current_round.player_b_dice
        )
        opponent_dice_count = (
            self.current_round.player_b_dice_count
            if is_player_a
            else self.current_round.player_a_dice_count
        )
        player_dice_count = (
            self.current_round.player_a_dice_count
            if is_player_a
            else self.current_round.player_b_dice_count
        )

        available_actions = self.get_available_actions_for_player(is_player_a)

        return {
            "player_dice": player_dice,
            "player_dice_count": player_dice_count,
            "opponent_dice_count": opponent_dice_count,
            "total_dice": player_dice_count + opponent_dice_count,
            "current_bid": {
                "quantity": self.current_round.current_bid[0],
                "face_value": self.current_round.current_bid[1],
            } if self.current_round.current_bid else None,
            "bidder": self.current_round.bidder,
            "available_actions": [a.value for a in available_actions],
            "current_round_number": self.current_round.round_number,
        }

    def get_game_state_for_llm(self, is_player_a: bool) -> Dict[str, Any]:
        """Get game state formatted for LLM agent."""
        if self.current_round is None:
            raise RuntimeError("No active round")

        player_name = "player1" if is_player_a else "player2"
        opponent_name = "player2" if is_player_a else "player1"

        player_dice = (
            self.current_round.player_a_dice
            if is_player_a
            else self.current_round.player_b_dice
        )

        return {
            "round_num": self.current_round.round_number,
            "player_dice": {
                player_name: player_dice,
                opponent_name: [],  # Opponent's dice hidden
            },
            "player_dice_count": {
                "player1": self.current_round.player_a_dice_count,
                "player2": self.current_round.player_b_dice_count,
            },
            "current_bid": self.current_round.current_bid,
            "bidder": self.current_round.bidder,
            "challenger": self.current_round.challenger,
        }


# Global storage for Liar's Dice state managers
_liars_dice_managers: Dict[str, LiarsDiceStateManager] = {}


def get_liars_dice_manager(game_ws_id: str) -> LiarsDiceStateManager:
    """Get or create a Liar's Dice state manager for a game session."""
    if game_ws_id not in _liars_dice_managers:
        _liars_dice_managers[game_ws_id] = LiarsDiceStateManager(game_ws_id)
    return _liars_dice_managers[game_ws_id]


def remove_liars_dice_manager(game_ws_id: str) -> None:
    """Remove a Liar's Dice state manager when game ends."""
    if game_ws_id in _liars_dice_managers:
        del _liars_dice_managers[game_ws_id]
