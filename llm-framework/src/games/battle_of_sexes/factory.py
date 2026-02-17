from src.abstract_factory import AbstractGameFactory, RunConfig
from src.base import Agent, Game, GameConfig, GameLogger, Role
from src.games.battle_of_sexes import (
    BattleOfSexesGame,
    BattleOfSexesGameConfig,
    BattleOfSexesGameLogger,
    BattleOfSexesRole,
    create_round_state_from_dict,
)
from src.games.battle_of_sexes.agents import BattleOfSexesAgentType, agent_factory


def deserialize_reward_map(data: dict) -> dict[tuple[bool, bool], tuple[int, int]]:
    """Convert reward map from config format to internal format"""
    deserialized = {}
    move_map = {"activity1": True, "activity2": False}

    for key, rewards in data.items():
        moves = key.replace("{", "").replace("}", "").split(",")
        p1_move = move_map[moves[0].strip()]
        p2_move = move_map[moves[1].strip()]
        deserialized[(p1_move, p2_move)] = tuple(rewards)
    return deserialized


class BattleOfSexesGameFactory(AbstractGameFactory):
    """Factory for creating Battle of Sexes game components"""

    def get_game_class(self) -> type[Game]:
        return BattleOfSexesGame

    def get_game_config(self, game_config: dict) -> GameConfig:
        reward_map = deserialize_reward_map(game_config["reward_map"])
        game_config["reward_map"] = reward_map
        return BattleOfSexesGameConfig(**game_config)

    def get_role(self, role: str) -> Role:
        return BattleOfSexesRole()

    def get_agent(
        self,
        agent_type_name: str,
        raw_agent_configs: dict,
        game_logger: GameLogger,
        session_id: str | None = None,
        user_id: str | None = None,
    ) -> Agent:
        agent_type = BattleOfSexesAgentType(agent_type_name)
        return agent_factory(
            agent_type, raw_agent_configs, game_logger, session_id, user_id, "battle_of_sexes"
        )

    def get_game_logger(self, game_config: RunConfig) -> GameLogger:
        return BattleOfSexesGameLogger(game_config)

    def get_round_state_creator(self):
        return create_round_state_from_dict
