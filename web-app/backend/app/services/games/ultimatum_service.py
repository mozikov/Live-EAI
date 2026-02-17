"""
Ultimatum game service for LLM agent integration.

This service handles the sequential nature of Ultimatum game where
the proposer makes an offer and the responder accepts or rejects.
"""
from __future__ import annotations

from typing import Any

from app.enums.game_type import GameType
from app.enums.ultimatum_action import UltimatumResponseEnum
from app.infrastructure.logging_config import logger
from app.models.game_strategy.game_strategy_table import GameStrategy

from .actions import GameAction, UltimatumProposalAction, UltimatumResponseAction
from .game_base_service import GameServiceAbstract


class UltimatumService(GameServiceAbstract):
    """Service for Ultimatum game integration with LLM agent."""

    game_type = GameType.SEQUENTIAL

    def __init__(self) -> None:
        super().__init__()
        self._request_message: dict[str, Any] = {
            "game_name": "ultimatum",
            "game_config": {
                "total_sum": 10,
            },
            "current_state": {},
            "state_history": [],
            "agent_name": "player2",
            "agent_role": "responder",
            "agent_type": "llm",
            "agent_config": {
                "emotion_name": "none",
                "emotion_reason": "simple",
                "keywords": {
                    "coplayer": "opponent",
                    "currency": "points",
                },
                "model_name": "",
                "model_provider": "",
                "need_check_inner_emotion": False,
                "need_demonstrate_emotion": False,
                "use_scratchpad": False,
            },
        }
        self._is_proposer: bool = False
        self._total_sum: int = 10
        self._decision: GameAction | None = None
        self._emotion: str = ""

    def set_reward_map(self, strategies: list[GameStrategy]) -> None:
        """Ultimatum doesn't use a static reward map.
        Payoffs are calculated dynamically based on proposal and response.
        """
        pass

    def process_decision_data(self, decision_data: dict[str, Any]) -> None:
        """Process decision from LLM agent for Ultimatum.

        Expected decision_data format for proposer:
        {
            "action": {
                "amount_to_keep": 7,
                "amount_to_give": 3,
                "scratchpad": "reasoning..."
            },
            "inner_emotion": {"name": "...", "reason": "..."},
            "outer_emotion": {"name": "...", "reason": "..."}
        }

        Expected decision_data format for responder:
        {
            "action": {
                "agree": true | false,
                "scratchpad": "reasoning..."
            },
            "inner_emotion": {"name": "...", "reason": "..."},
            "outer_emotion": {"name": "...", "reason": "..."}
        }
        """
        action_data = decision_data.get("action", {})
        scratchpad = action_data.get("scratchpad")
        emotion = decision_data.get("outer_emotion", {})
        self._emotion = emotion.get("name", "")

        if self._is_proposer:
            # Proposer action
            amount_to_keep = action_data.get("amount_to_keep", 0)
            amount_to_give = action_data.get("amount_to_give", self._total_sum - amount_to_keep)
            self._decision = UltimatumProposalAction(
                amount_to_keep=amount_to_keep,
                amount_to_give=amount_to_give,
                scratchpad=scratchpad,
                emotion=self._emotion or None,
            )
            logger.info(f"Ultimatum proposer decision: keep {amount_to_keep}, give {amount_to_give}, emotion: {self._emotion}")
        else:
            # Responder action
            agree = action_data.get("agree", False)
            response = UltimatumResponseEnum.ACCEPT if agree else UltimatumResponseEnum.REJECT
            self._decision = UltimatumResponseAction(
                response=response,
                scratchpad=scratchpad,
                emotion=self._emotion or None,
            )
            logger.info(f"Ultimatum responder decision: {response.value}, emotion: {self._emotion}")

    def update_state_for_request(
        self,
        current_state: dict[str, Any],
        state_history: list[dict[str, Any]],
        is_proposer: bool = False,
    ) -> None:
        """Update the request message with current game state.

        Args:
            current_state: Current round state
            state_history: History of previous rounds
            is_proposer: True if requesting action from proposer
        """
        self._is_proposer = is_proposer
        self._request_message["current_state"] = current_state
        self._request_message["state_history"] = state_history
        self._request_message["agent_role"] = "proposer" if is_proposer else "responder"
        self._request_message["agent_type"] = "proposer_llm" if is_proposer else "responder_llm"
        self._request_message["agent_name"] = "player1" if is_proposer else "player2"

        logger.info(
            f"Ultimatum state updated for {'proposer' if is_proposer else 'responder'}: "
            f"current_state={current_state}"
        )

    def set_game_config(self, total_sum: int = 10) -> None:
        """Set game configuration.

        Args:
            total_sum: Total amount to split
        """
        self._total_sum = total_sum
        self._request_message["game_config"]["total_sum"] = total_sum

    def process_and_build_action(self, decision_data: dict[str, Any]) -> GameAction:
        """Process decision data and build appropriate action.

        Args:
            decision_data: Raw decision from LLM

        Returns:
            UltimatumProposalAction or UltimatumResponseAction
        """
        self.process_decision_data(decision_data)
        if self._decision is None:
            raise ValueError("No decision was made")
        return self._decision

    def build_action_from_decision(self) -> GameAction:
        """Build action from stored decision."""
        if self._decision is None:
            raise ValueError("No decision available")
        return self._decision

    @property
    def request_message(self) -> dict[str, Any]:
        return self._request_message
