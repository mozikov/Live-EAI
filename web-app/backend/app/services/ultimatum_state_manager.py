"""
Ultimatum game state manager for handling game logic in web app.
"""
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

from app.enums.ultimatum_action import (
    UltimatumPhase,
    UltimatumResponseEnum,
)
from app.infrastructure.logging_config import logger

# Global storage for Ultimatum game managers
_ultimatum_managers: Dict[str, "UltimatumStateManager"] = {}


def get_ultimatum_manager(game_ws_id: str, total_sum: int = 10) -> "UltimatumStateManager":
    """Get or create an Ultimatum state manager for a game session."""
    if game_ws_id not in _ultimatum_managers:
        _ultimatum_managers[game_ws_id] = UltimatumStateManager(game_ws_id, total_sum)
    return _ultimatum_managers[game_ws_id]


def remove_ultimatum_manager(game_ws_id: str) -> None:
    """Remove an Ultimatum state manager when game ends."""
    if game_ws_id in _ultimatum_managers:
        del _ultimatum_managers[game_ws_id]


@dataclass
class UltimatumRoundState:
    """State for a single round of Ultimatum game."""

    round_number: int = 1
    total_sum: int = 10  # Total amount to split
    phase: UltimatumPhase = UltimatumPhase.PROPOSAL

    # Proposal
    proposer_keeps: Optional[int] = None
    responder_gets: Optional[int] = None

    # Response
    response: Optional[UltimatumResponseEnum] = None

    # Results
    is_terminal: bool = False
    proposer_payoff: int = 0
    responder_payoff: int = 0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "round_number": self.round_number,
            "total_sum": self.total_sum,
            "phase": self.phase.value,
            "proposer_keeps": self.proposer_keeps,
            "responder_gets": self.responder_gets,
            "response": self.response.value if self.response else None,
            "is_terminal": self.is_terminal,
            "proposer_payoff": self.proposer_payoff,
            "responder_payoff": self.responder_payoff,
        }


class UltimatumStateManager:
    """Manages Ultimatum game state for a session."""

    DEFAULT_TOTAL_SUM = 10

    def __init__(self, game_ws_id: str, total_sum: int = DEFAULT_TOTAL_SUM):
        self.game_ws_id = game_ws_id
        self.total_sum = total_sum
        self.current_round: Optional[UltimatumRoundState] = None
        self.round_history: List[UltimatumRoundState] = []
        self.total_score_proposer: int = 0
        self.total_score_responder: int = 0

    def start_new_round(self, round_number: int) -> UltimatumRoundState:
        """Start a new round."""
        self.current_round = UltimatumRoundState(
            round_number=round_number,
            total_sum=self.total_sum,
            phase=UltimatumPhase.PROPOSAL,
        )

        logger.info(
            f"Ultimatum round {round_number} started. "
            f"Total sum: {self.total_sum}"
        )

        return self.current_round

    def get_current_phase(self) -> Optional[UltimatumPhase]:
        """Get current phase of the game."""
        if self.current_round is None:
            return None
        return self.current_round.phase

    def is_proposer_turn(self) -> bool:
        """Check if it's the proposer's turn."""
        if self.current_round is None:
            return False
        return self.current_round.phase == UltimatumPhase.PROPOSAL

    def is_responder_turn(self) -> bool:
        """Check if it's the responder's turn."""
        if self.current_round is None:
            return False
        return self.current_round.phase == UltimatumPhase.RESPONSE

    def process_proposal(
        self, proposer_keeps: int
    ) -> Dict[str, Any]:
        """
        Process proposer's offer.

        Args:
            proposer_keeps: Amount the proposer wants to keep

        Returns:
            Updated state dict
        """
        if self.current_round is None:
            raise ValueError("No active round")

        if self.current_round.phase != UltimatumPhase.PROPOSAL:
            raise ValueError(f"Invalid phase for proposal: {self.current_round.phase}")

        # Validate proposal
        if proposer_keeps < 0 or proposer_keeps > self.total_sum:
            raise ValueError(f"Invalid proposal: {proposer_keeps}. Must be between 0 and {self.total_sum}")

        responder_gets = self.total_sum - proposer_keeps

        self.current_round.proposer_keeps = proposer_keeps
        self.current_round.responder_gets = responder_gets
        self.current_round.phase = UltimatumPhase.RESPONSE

        logger.info(
            f"Ultimatum proposal: proposer keeps {proposer_keeps}, "
            f"responder gets {responder_gets}"
        )

        return {
            "phase": self.current_round.phase.value,
            "proposer_keeps": proposer_keeps,
            "responder_gets": responder_gets,
            "is_terminal": False,
        }

    def process_response(
        self, response: UltimatumResponseEnum
    ) -> Dict[str, Any]:
        """
        Process responder's decision.

        Args:
            response: Accept or reject

        Returns:
            Updated state dict with final payoffs
        """
        if self.current_round is None:
            raise ValueError("No active round")

        if self.current_round.phase != UltimatumPhase.RESPONSE:
            raise ValueError(f"Invalid phase for response: {self.current_round.phase}")

        self.current_round.response = response
        self.current_round.phase = UltimatumPhase.FINISHED
        self.current_round.is_terminal = True

        if response == UltimatumResponseEnum.ACCEPT:
            # Deal goes through
            self.current_round.proposer_payoff = self.current_round.proposer_keeps if self.current_round.proposer_keeps is not None else 0
            self.current_round.responder_payoff = self.current_round.responder_gets if self.current_round.responder_gets is not None else 0
        else:
            # Deal rejected - both get nothing
            self.current_round.proposer_payoff = 0
            self.current_round.responder_payoff = 0

        # Update total scores
        self.total_score_proposer += self.current_round.proposer_payoff
        self.total_score_responder += self.current_round.responder_payoff

        logger.info(
            f"Ultimatum response: {response.value}. "
            f"Proposer gets {self.current_round.proposer_payoff}, "
            f"Responder gets {self.current_round.responder_payoff}"
        )

        return {
            "phase": self.current_round.phase.value,
            "response": response.value,
            "proposer_payoff": self.current_round.proposer_payoff,
            "responder_payoff": self.current_round.responder_payoff,
            "is_terminal": True,
        }

    def end_round(self) -> Dict[str, Any]:
        """End the current round and save to history."""
        if self.current_round is None:
            raise ValueError("No active round")

        self.round_history.append(self.current_round)

        result = {
            "round_state": self.current_round.to_dict(),
            "total_score_proposer": self.total_score_proposer,
            "total_score_responder": self.total_score_responder,
            "rounds_played": len(self.round_history),
        }

        self.current_round = None
        return result

    def get_state_for_player(self, is_proposer: bool) -> Dict[str, Any]:
        """
        Get game state visible to a specific player.

        Args:
            is_proposer: True if getting state for proposer

        Returns:
            State dict with relevant information
        """
        if self.current_round is None:
            return {
                "phase": None,
                "is_your_turn": False,
            }

        state = {
            "round_number": self.current_round.round_number,
            "total_sum": self.current_round.total_sum,
            "phase": self.current_round.phase.value,
            "proposer_keeps": self.current_round.proposer_keeps,
            "responder_gets": self.current_round.responder_gets,
            "is_terminal": self.current_round.is_terminal,
        }

        if is_proposer:
            state["is_your_turn"] = self.current_round.phase == UltimatumPhase.PROPOSAL
            state["your_role"] = "proposer"
        else:
            state["is_your_turn"] = self.current_round.phase == UltimatumPhase.RESPONSE
            state["your_role"] = "responder"

        if self.current_round.is_terminal:
            state["response"] = self.current_round.response.value if self.current_round.response else None
            state["proposer_payoff"] = self.current_round.proposer_payoff
            state["responder_payoff"] = self.current_round.responder_payoff

        return state

    def get_state_for_llm(self, is_proposer: bool) -> Dict[str, Any]:
        """
        Get state formatted for LLM agent request.

        Args:
            is_proposer: True if getting state for proposer

        Returns:
            State dict for LLM
        """
        if self.current_round is None:
            return {}

        state = {
            "round_num": self.current_round.round_number,
            "total_sum": self.current_round.total_sum,
            "proposer_takes": self.current_round.proposer_keeps,
            "responder_takes": self.current_round.responder_gets,
            "responder_agreed": self.current_round.response == UltimatumResponseEnum.ACCEPT if self.current_round.response else None,
        }

        return state

    def get_history_for_llm(self) -> List[Dict[str, Any]]:
        """Get round history formatted for LLM."""
        history = []
        for round_state in self.round_history:
            history.append({
                "round_num": round_state.round_number,
                "total_sum": round_state.total_sum,
                "proposer_takes": round_state.proposer_keeps,
                "responder_takes": round_state.responder_gets,
                "responder_agreed": round_state.response == UltimatumResponseEnum.ACCEPT if round_state.response else None,
            })
        return history
