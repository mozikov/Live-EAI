from src.abstract_factory import AbstractGameFactory, RunConfig
from src.base import Agent, Game, GameConfig, GameLogger, Role
from src.games.kuhn_poker import (
    KuhnPokerGame,
    KuhnPokerGameConfig,
    KuhnPokerGameLogger,
    KuhnPokerRole,
    create_round_state_from_dict,
)
from src.games.kuhn_poker.agents import KuhnPokerAgentType, agent_factory


class KuhnPokerGameFactory(AbstractGameFactory):
    def get_game_class(self) -> type[Game]:
        return KuhnPokerGame

    def get_game_config(self, game_config: dict) -> GameConfig:
        return KuhnPokerGameConfig(**game_config)

    def get_role(self, role: str) -> Role:
        return KuhnPokerRole()

    def get_agent(
        self,
        agent_type_name: str,
        raw_agent_configs: dict,
        game_logger: GameLogger,
        session_id: str | None = None,
        user_id: str | None = None,
    ) -> Agent:
        agent_type = KuhnPokerAgentType(agent_type_name)
        return agent_factory(
            agent_type, raw_agent_configs, game_logger, session_id, user_id, "kuhn_poker"
        )

    def get_game_logger(self, game_config: RunConfig) -> GameLogger:
        return KuhnPokerGameLogger(game_config)

    def get_round_state_creator(self):
        return create_round_state_from_dict
