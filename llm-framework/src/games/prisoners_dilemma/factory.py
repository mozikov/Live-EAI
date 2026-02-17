from src.abstract_factory import AbstractGameFactory, RunConfig
from src.base import Agent, Game, GameConfig, GameLogger, Role
from src.games.prisoners_dilemma import (
    PrisonersDilemaRole,
    PrisonersDilemmaGame,
    PrisonersDilemmaGameConfig,
    PrisonersDilemmaGameLogger,
    create_round_state_from_dict,
)
from src.games.prisoners_dilemma.agents import PrisonersDilemmaAgentType, agent_factory


def deserialize_reward_map(data: dict) -> dict[tuple[bool, bool], tuple[int, int]]:
    deserialized = {}
    move_map = {"move1": True, "move2": False}

    for key, rewards in data.items():
        moves = key.replace("{", "").replace("}", "").split("move")[1:]
        p1_move = move_map[f"move{moves[0]}"]
        p2_move = move_map[f"move{moves[1]}"]
        deserialized[(p1_move, p2_move)] = tuple(rewards)
    return deserialized


class PrisonersDilemmaGameFactory(AbstractGameFactory):
    def get_game_class(self) -> type[Game]:
        return PrisonersDilemmaGame

    def get_game_config(self, game_config: dict) -> GameConfig:
        reward_map = deserialize_reward_map(game_config["reward_map"])
        game_config["reward_map"] = reward_map
        return PrisonersDilemmaGameConfig(**game_config)

    def get_role(self, role: str) -> Role:
        return PrisonersDilemaRole()

    def get_agent(
        self,
        agent_type_name: str,
        raw_agent_configs: dict,
        game_logger: GameLogger,
        session_id: str | None = None,
        user_id: str | None = None,
    ) -> Agent:
        agent_type = PrisonersDilemmaAgentType(agent_type_name)
        return agent_factory(
            agent_type, raw_agent_configs, game_logger, session_id, user_id, "prisoners_dilemma"
        )

    def get_game_logger(self, game_config: RunConfig) -> GameLogger:
        return PrisonersDilemmaGameLogger(game_config)

    def get_round_state_creator(self):
        return create_round_state_from_dict
