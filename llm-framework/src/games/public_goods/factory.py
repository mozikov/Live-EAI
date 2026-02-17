from src.abstract_factory import AbstractGameFactory, RunConfig
from src.base import Agent, Game, GameConfig, GameLogger, Role
from src.games.public_goods import (
    PublicGoodsGame,
    PublicGoodsGameConfig,
    PublicGoodsGameLogger,
    PublicGoodsRole,
    create_round_state_from_dict,
)
from src.games.public_goods.agents import PublicGoodsAgentType, agent_factory


class PublicGoodsGameFactory(AbstractGameFactory):
    def get_game_class(self) -> type[Game]:
        return PublicGoodsGame

    def get_game_config(self, game_config: dict) -> GameConfig:
        return PublicGoodsGameConfig(**game_config)

    def get_role(self, role: str) -> Role:
        return PublicGoodsRole()

    def get_agent(
        self,
        agent_type_name: str,
        raw_agent_configs: dict,
        game_logger: GameLogger,
        session_id: str | None = None,
        user_id: str | None = None,
    ) -> Agent:
        agent_type = PublicGoodsAgentType(agent_type_name)
        return agent_factory(
            agent_type, raw_agent_configs, game_logger, session_id, user_id, "public_goods"
        )

    def get_game_logger(self, game_config: RunConfig) -> GameLogger:
        return PublicGoodsGameLogger(game_config)

    def get_round_state_creator(self):
        return create_round_state_from_dict
