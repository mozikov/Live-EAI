from __future__ import annotations

from typing import Any

from app.enums.game_type import GameType
from app.enums.strategy_enum import StrategyEnum
from app.infrastructure.logging_config import logger
from app.models.game_strategy.game_strategy_table import GameStrategy

from .actions import GameAction, SimultaneousAction
from .game_base_service import GameServiceAbstract


class BattleOfSexesService(GameServiceAbstract):
    game_type = GameType.SIMULTANEOUS
    def __init__(self) -> None:
        self._request_message: dict[str, Any] = {
            "game_name": "battle_of_sexes",
            "game_config": {
                "n_rounds": 0,
                "reward_map": {
                    "{activity1},{activity1}": [],
                    "{activity1},{activity2}": [],
                    "{activity2},{activity1}": [],
                    "{activity2},{activity2}": [],
                },
            },
            "current_state": {},
            "state_history": [],
            "agent_name": "player2",
            "agent_role": "battle_of_sexes_role",
            "agent_type": "llm",
            "agent_config": {
                "emotion_name": "none",
                "emotion_reason": "simple",
                "keywords": {
                    "coplayer": "partner",
                    "currency": "points",
                    "activity1": "opera",
                    "activity2": "movies",
                },
                "model_name": "",
                "model_provider": "",
                "need_check_inner_emotion": False,
                "need_demonstrate_emotion": False,
                "use_scratchpad": False,
            },
        }

    def set_n_rounds(self, n_rounds: int) -> None:
        self._request_message["game_config"]["n_rounds"] = n_rounds

    def set_reward_map(self, strategies: list[GameStrategy]) -> None:
        strategy_combinations = {
            (StrategyEnum.COOPERATE, StrategyEnum.COOPERATE): "{activity1},{activity1}",
            (StrategyEnum.COOPERATE, StrategyEnum.DEFECT): "{activity1},{activity2}",
            (StrategyEnum.DEFECT, StrategyEnum.COOPERATE): "{activity2},{activity1}",
            (StrategyEnum.DEFECT, StrategyEnum.DEFECT): "{activity2},{activity2}",
        }

        for strategy in strategies:
            key = strategy_combinations.get(
                (strategy.playerA_strategy, strategy.playerB_strategy)
            )
            if key:
                self._request_message["game_config"]["reward_map"][key] = [
                    strategy.playerA_payoff,
                    strategy.playerB_payoff,
                ]

    def process_decision_data(self, decision_data: dict[str, Any]) -> None:
        action_data = decision_data.get("action", {})
        # database matching:
        #   activity1 to cooperate
        #   activity2 to defect
        self._decision = action_data.get("choose_activity1")
        self._scratchpad = action_data.get("scratchpad", "")
        emotion = decision_data.get("outer_emotion", {})
        self._emotion = emotion.get("name", "")

        logger.info(
            f"decision: {self._decision}. "
            f"emotion: {self._emotion}. "
            f"scratchpad: {self._scratchpad}. "
        )

        if self._decision is None:
            logger.error(
                f"Failed to process decision from server. Decision data: {decision_data}"
            )
            raise RuntimeError("Failed to get decision from server")

    def build_action_from_decision(self) -> GameAction:
        """Build SimultaneousAction from the processed decision."""
        return SimultaneousAction(
            cooperate=bool(self._decision),
            emotion=self._emotion or None,
            scratchpad=self._scratchpad or None,
        )
