"""
Ultimatum game action enums and utilities.
"""
from enum import Enum
from typing import List


class UltimatumPhase(str, Enum):
    """Phases of Ultimatum game."""
    PROPOSAL = "proposal"  # Proposer makes an offer
    RESPONSE = "response"  # Responder accepts or rejects
    FINISHED = "finished"  # Round is complete


class UltimatumResponseEnum(str, Enum):
    """Response actions for the responder."""
    ACCEPT = "accept"
    REJECT = "reject"


def get_available_responses() -> List[UltimatumResponseEnum]:
    """Get available response actions."""
    return [UltimatumResponseEnum.ACCEPT, UltimatumResponseEnum.REJECT]
