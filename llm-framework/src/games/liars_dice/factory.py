from src.abstract_factory import AbstractGameFactory, RunConfig
from src.base import Agent, Game, GameConfig, GameLogger, Role
from src.games.liars_dice import (
    LiarsDiceGame,
    LiarsDiceGameConfig,
    LiarsDiceGameLogger,
    LiarsDiceRole,
    create_round_state_from_dict,
)
from src.games.liars_dice.agents import LiarsDiceAgentType, agent_factory


class LiarsDiceGameFactory(AbstractGameFactory):
    def get_game_class(self) -> type[Game]:
        return LiarsDiceGame

    def get_game_config(self, game_config: dict) -> GameConfig:
        return LiarsDiceGameConfig(**game_config)

    def get_role(self, role: str) -> Role:
        return LiarsDiceRole()

    def get_agent(
        self,
        agent_type_name: str,
        raw_agent_configs: dict,
        game_logger: GameLogger,
        session_id: str | None = None,
        user_id: str | None = None,
    ) -> Agent:
        agent_type = LiarsDiceAgentType(agent_type_name)
        return agent_factory(
            agent_type, raw_agent_configs, game_logger, session_id, user_id, "liars_dice"
        )

    def get_game_logger(self, game_config: RunConfig) -> GameLogger:
        return LiarsDiceGameLogger(game_config)

    def get_round_state_creator(self):
        return create_round_state_from_dict


