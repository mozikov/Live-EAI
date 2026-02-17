"""
Agent service for LLM integration.

This module provides the base agent class that handles communication
with the LLM framework and delegates game-specific logic to game services.
"""
from __future__ import annotations

import random
import uuid
from abc import ABC, abstractmethod
from typing import TYPE_CHECKING, Any

import httpx
from fastapi import Depends

from app.enums.env_enum import EnvEnum
from app.enums.game_type import GameType
from app.enums.kuhn_poker_action import KuhnPokerActionEnum
from app.infrastructure.config import settings
from app.infrastructure.db import get_user_repository
from app.infrastructure.logging_config import logger
from app.repositories.user_repository import UserRepository
from app.services.games.actions import GameAction, GameState, SequentialAction, SimultaneousAction
from app.services.games.game_base_service import GameServiceAbstract

if TYPE_CHECKING:
    from app.services.game_manager import GameManager


class AgentServiceAbstract(ABC):
    """
    Abstract base class for LLM agents.

    Handles communication with the LLM framework and provides
    a unified interface for making moves in both simultaneous
    and sequential games.
    """

    llm_url: str
    agent_name: str
    model_name: str
    model_provider: str
    email: str

    def __init__(self, user_repo: UserRepository = Depends(get_user_repository)):
        self.game_manager: GameManager | None = None
        self.game_service: GameServiceAbstract | None = None
        self.user_repo = user_repo
        self.round_count: int = 0

        agent_user = self.user_repo.get_user_by_email(self.email)
        if not agent_user:
            raise RuntimeError("agent user not found.")
        self.agent_user = agent_user

    @abstractmethod
    def init(self) -> None:
        """Initialize the agent with game-specific configuration."""
        pass

    @abstractmethod
    def get_id(self) -> uuid.UUID:
        """Get the agent's user ID."""
        pass

    def set_game_manager(self, game_manager: GameManager) -> None:
        self.game_manager = game_manager

    def set_game_service(self, game_service: GameServiceAbstract) -> None:
        self.game_service = game_service

    async def make_move(self) -> None:
        """
        Make a move for simultaneous games.

        This method is used for games like Prisoner's Dilemma where
        both players move at the same time.
        """
        if not self.game_manager:
            raise RuntimeError("Game Manager not initialized")
        if not self.game_service:
            raise RuntimeError("Game service not initialized")

        action = await self._get_action_from_llm()

        # Apply the action to the game manager
        self.game_service.apply_action_to_manager(self.game_manager, action)

    async def make_sequential_move(self, state: GameState) -> GameAction:
        """
        Make a move for sequential games.

        This method is used for games like Kuhn Poker where
        players take turns.

        Args:
            state: Current game state including available actions

        Returns:
            The action to take
        """
        if not self.game_manager:
            raise RuntimeError("Game Manager not initialized")
        if not self.game_service:
            raise RuntimeError("Game service not initialized")

        # Update game service with current state
        self.game_service.update_state_for_action(state)

        # Get action from LLM
        action = await self._get_action_from_llm(state)

        return action

    async def _get_action_from_llm(
        self,
        state: GameState | None = None,
    ) -> GameAction:
        """
        Get an action from the LLM service.

        Args:
            state: Optional game state for sequential games

        Returns:
            A GameAction (SimultaneousAction or SequentialAction)
        """
        if not self.game_manager:
            raise RuntimeError("Game Manager not initialized")
        if not self.game_service:
            raise RuntimeError("Game service not initialized")

        # Prepare request message with session_id and user_id for LangFuse tracing
        request_payload = self.game_service.request_message.copy()
        request_payload["session_id"] = str(self.game_manager.get_game_session_id())
        request_payload["user_id"] = str(self.game_manager.get_user().id)

        logger.info(
            f"Game session {self.game_manager.get_game_session_id()}: "
            f"request to {self.llm_url}/process_game_action. "
            f"Payload {request_payload}"
        )

        # Use random action in LOCAL/STAGING unless USE_LLM_AGENT is True
        if settings.ENVIRONMENT in (EnvEnum.LOCAL, EnvEnum.STAGING) and not settings.USE_LLM_AGENT:
            return self._get_random_action(state)

        try:
            async with httpx.AsyncClient(timeout=120.0) as client:
                response = await client.post(
                    f"{self.llm_url}/process_game_action",
                    json=request_payload,
                )
        except Exception as e:
            logger.error(f"Error while requesting LLM service: {e}")
            raise RuntimeError("Error while requesting LLM service")

        logger.info(
            f"Game session {self.game_manager.get_game_session_id()}: "
            f"response status {response.status_code}"
        )

        if response.status_code == 200:
            decision_data = response.json()
            logger.info(
                f"Game session {self.game_manager.get_game_session_id()}: "
                f"response data: {decision_data}"
            )
            return self.game_service.process_and_build_action(decision_data)
        else:
            raise RuntimeError(
                f"Failed to get decision from server, status code: {response.status_code}"
            )

    def _get_random_action(self, state: GameState | None = None) -> GameAction:
        """
        Get a random action for testing purposes.

        Args:
            state: Optional game state for sequential games

        Returns:
            A random GameAction
        """
        if not self.game_service:
            raise RuntimeError("Game service not initialized")

        if self.game_service.game_type == GameType.SEQUENTIAL:
            # For sequential games, pick from available actions
            if state and state.available_actions:
                action_str = random.choice(state.available_actions)
                action_type = KuhnPokerActionEnum.from_value(action_str)
                return SequentialAction(action_type=action_type)
            else:
                # Default to check if no state provided
                return SequentialAction(action_type=KuhnPokerActionEnum.CHECK)
        else:
            # For simultaneous games, random cooperate/defect
            cooperate = random.choice([True, False])
            return SimultaneousAction(cooperate=cooperate)

    def add_results(self, results: dict[str, Any]) -> None:
        """Add round results to the game service for history tracking."""
        if not self.game_service:
            raise RuntimeError("Game service not initialized")
        self.game_service.add_results(results)
