from abc import ABC, abstractmethod

from src.base import Agent, Game, GameConfig, GameLogger, Player, Role
from src.config import PlayerConfig, RunConfig


class AbstractGameFactory(ABC):
    def get_game(self, config: RunConfig) -> Game:
        logger = self.get_game_logger(config)
        game_class = self.get_game_class()
        players = self.get_players(config.players, logger)
        game_config = self.get_game_config(config.game_config)
        game = game_class(game_config, players, logger)
        return game

    @abstractmethod
    def get_game_class(self) -> type[Game]:
        raise NotImplementedError

    @abstractmethod
    def get_game_config(self, game_config: dict) -> GameConfig:
        raise NotImplementedError

    def get_players(self, players_config: dict, game_logger: GameLogger) -> list[Player]:
        players = []
        for player_name, raw_player_config in players_config.items():
            player_config = PlayerConfig(**raw_player_config)
            role = self.get_role(player_config.role)
            agent = self.get_agent(
                player_config.agent_type, player_config.agent_configs, game_logger
            )
            player = Player(role, agent, player_name)
            players.append(player)
        return players

    @abstractmethod
    def get_role(self, role: str) -> Role:
        raise NotImplementedError

    @abstractmethod
    def get_agent(
        self,
        agent_type_name: str,
        raw_agent_configs: dict,
        game_logger: GameLogger,
        session_id: str | None = None,
        user_id: str | None = None,
    ) -> Agent:
        raise NotImplementedError

    @abstractmethod
    def get_game_logger(self, game_config: RunConfig) -> GameLogger:
        raise NotImplementedError

    @abstractmethod
    def get_round_state_creator(self):
        raise NotImplementedError
