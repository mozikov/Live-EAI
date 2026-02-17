from src.abstract_factory import AbstractGameFactory, RunConfig
from src.base import Agent, Game, GameConfig, GameLogger, Role
from src.games.ultimatum import (
    ProposerRole,
    ResponderRole,
    UltimatumGame,
    UltimatumGameConfig,
    UltimatumGameLogger,
    create_round_state_from_dict,
)
from src.games.ultimatum.agents import UltimatumAgentType, agent_factory


class UltimatumGameFactory(AbstractGameFactory):
    def get_game_class(self) -> type[Game]:
        return UltimatumGame

    def get_game_config(self, game_config: dict) -> GameConfig:
        return UltimatumGameConfig(**game_config)

    def get_role(self, role: str) -> Role:
        if role == "proposer":
            return ProposerRole()
        if role == "responder":
            return ResponderRole()
        raise ValueError(f"Unknown role {role}")

    def get_agent(
        self,
        agent_type_name: str,
        raw_agent_configs: dict,
        game_logger: GameLogger,
        session_id: str | None = None,
        user_id: str | None = None,
    ) -> Agent:
        agent_type = UltimatumAgentType(agent_type_name)
        return agent_factory(
            agent_type, raw_agent_configs, game_logger, session_id, user_id, "ultimatum"
        )

    def get_game_logger(self, game_config: RunConfig) -> GameLogger:
        return UltimatumGameLogger(game_config)

    def get_round_state_creator(self):
        return create_round_state_from_dict
