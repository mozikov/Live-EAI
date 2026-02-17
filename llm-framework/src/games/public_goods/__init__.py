from abc import ABC, abstractmethod
from dataclasses import dataclass, field

from src.base import (
    Action,
    Agent,
    Game,
    GameConfig,
    GameLogger,
    Player,
    Role,
    RoundState,
    State,
    log_game_event,
)
from src.config import RunConfig


class PublicGoodsAction(Action):
    contribution: int = 0


class PublicGoodsRole(Role):
    name = "public_goods_role"


class PublicGoodsAgent(Agent["PublicGoodsGameState", PublicGoodsAction], ABC):
    @abstractmethod
    def make_step(self, state: "PublicGoodsGameState") -> PublicGoodsAction:
        pass


@dataclass
class PublicGoodsGameConfig(GameConfig):
    starting_tokens: int = field(default=10)
    multiplier: float = field(default=1)


@dataclass
class PublicGoodsGameRoundState(RoundState[PublicGoodsAction]):
    public_pot: int = field(default=0)
    player_contributions: dict[Player[PublicGoodsAgent], int] = field(default_factory=dict)
    player_tokens: dict[Player[PublicGoodsAgent], int] = field(default_factory=dict)


def create_round_state_from_dict(
    state_dict: dict,
    players: dict[str, Player],
) -> PublicGoodsGameRoundState:
    """
    Create a PublicGoodsGameRoundState from a dictionary representation

    Args:
        state_dict: Dictionary containing the round state data
        players: Dictionary mapping player names to Player objects

    Returns:
        PublicGoodsGameRoundState: The created round state
    """
    round_state = PublicGoodsGameRoundState()

    # Set the current round if provided
    round_state.round_num = state_dict.get("round_num", 0)

    # Set public goods-specific fields if present
    if "public_pot" in state_dict:
        round_state.public_pot = state_dict["public_pot"]

    if "player_contributions" in state_dict:
        for player_name, contribution in state_dict["player_contributions"].items():
            if player_name in players:
                round_state.player_contributions[players[player_name]] = contribution

    if "player_tokens" in state_dict:
        for player_name, tokens in state_dict["player_tokens"].items():
            if player_name in players:
                round_state.player_tokens[players[player_name]] = tokens

    # Initialize emotion dictionaries
    round_state.inner_emotions_after_player_turn = {}
    round_state.outer_emotions_after_player_turn = {}
    round_state.inner_emotions_after_round = {}
    round_state.outer_emotions_after_round = {}

    # Add actions if present
    if "actions" in state_dict:
        for player_name, action_data in state_dict["actions"].items():
            if player_name in players:
                player = players[player_name]
                action = PublicGoodsAction(contribution=action_data["contribution"])
                round_state.actions[player] = action

    return round_state


@dataclass
class PublicGoodsGameState(State[PublicGoodsGameRoundState, PublicGoodsGameConfig]):
    current_round_state: PublicGoodsGameRoundState = field(
        default_factory=PublicGoodsGameRoundState
    )


class PublicGoodsGameLogger(GameLogger[PublicGoodsGameState, PublicGoodsAgent, PublicGoodsAction]):
    def __init__(self, game_config: RunConfig):
        super().__init__("public_goods", game_config)


class PublicGoodsGame(
    Game[
        PublicGoodsGameState,
        PublicGoodsAgent,
        PublicGoodsAction,
        PublicGoodsGameConfig,
        PublicGoodsGameLogger,
    ]
):
    name: str = "public_goods"

    def initialize_state(self, players: list[Player[PublicGoodsAgent]]) -> PublicGoodsGameState:
        player_tokens = {player: self.config.starting_tokens for player in players}
        round_state = PublicGoodsGameRoundState(player_tokens=player_tokens)
        return PublicGoodsGameState(game_config=self.config, current_round_state=round_state)

    def flush_round_state(self, state: PublicGoodsGameState, round: int) -> PublicGoodsGameState:
        previous_state = state.current_round_state
        history = state.history + [previous_state]
        new_state = PublicGoodsGameRoundState(
            round_num=round,
            public_pot=0,
            player_contributions={},
            player_tokens=previous_state.player_tokens.copy(),
        )
        state = PublicGoodsGameState(
            game_config=self.config, current_round_state=new_state, history=history
        )
        return state

    @log_game_event
    def process_player_action(
        self,
        state: PublicGoodsGameState,
        player: Player[PublicGoodsAgent],
        action: PublicGoodsAction,
    ) -> PublicGoodsGameState:
        state.current_round_state.player_contributions[player] = action.contribution
        state.current_round_state.player_tokens[player] -= action.contribution
        state.current_round_state.public_pot += action.contribution
        return state

    @log_game_event
    def on_round_end(self, state: PublicGoodsGameState) -> PublicGoodsGameState:
        mulitplied_pot = int(state.current_round_state.public_pot * self.config.multiplier)
        gain_per_player = int(mulitplied_pot / len(state.current_round_state.player_contributions))
        for player in state.current_round_state.player_contributions:
            state.current_round_state.player_tokens[player] += gain_per_player
        return state
