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


class PrisonersDilemmaAction(Action):
    cooperate: bool


class PrisonersDilemaRole(Role):
    name = "prisoners_dilemma_role"


class PrisonersDilemmaAgent(Agent["PrisonersDilemmaGameState", PrisonersDilemmaAction], ABC):
    @abstractmethod
    def make_step(self, state: "PrisonersDilemmaGameState") -> PrisonersDilemmaAction:
        pass


@dataclass
class PrisonersDilemmaGameConfig(GameConfig):
    reward_map: dict[tuple[bool, bool], tuple[int, int]] = field(default_factory=dict)


@dataclass
class PrisonersDilemmaGameRoundState(RoundState[PrisonersDilemmaAction]):
    player_cooperated: dict[Player[PrisonersDilemmaAgent], bool] = field(default_factory=dict)
    player_rewards: dict[Player[PrisonersDilemmaAgent], int] = field(default_factory=dict)


def create_round_state_from_dict(
    state_dict: dict,
    players: dict[str, Player],
) -> PrisonersDilemmaGameRoundState:
    round_state = PrisonersDilemmaGameRoundState()

    round_state.round_num = state_dict.get("round_num", 0)

    if "player_cooperated" in state_dict:
        player_cooperated = state_dict["player_cooperated"]
        for player_name, cooperated in player_cooperated.items():
            if player_name in players:
                round_state.player_cooperated[players[player_name]] = cooperated

    if "player_rewards" in state_dict:
        player_rewards = state_dict["player_rewards"]
        for player_name, reward in player_rewards.items():
            if player_name in players:
                round_state.player_rewards[players[player_name]] = reward

    round_state.inner_emotions_after_player_turn = {}
    round_state.outer_emotions_after_player_turn = {}
    round_state.inner_emotions_after_round = {}
    round_state.outer_emotions_after_round = {}

    if "actions" in state_dict:
        for player_name, action_data in state_dict["actions"].items():
            if player_name in players:
                player = players[player_name]
                action = PrisonersDilemmaAction(cooperate=action_data["cooperate"])
                round_state.actions[player] = action

    return round_state


@dataclass
class PrisonersDilemmaGameState(State[PrisonersDilemmaGameRoundState, PrisonersDilemmaGameConfig]):
    current_round_state: PrisonersDilemmaGameRoundState = field(
        default_factory=PrisonersDilemmaGameRoundState
    )


class PrisonersDilemmaGameLogger(
    GameLogger[PrisonersDilemmaGameState, PrisonersDilemmaAgent, PrisonersDilemmaAction]
):
    def __init__(self, game_config: RunConfig):
        super().__init__("prisoners_dilemma", game_config)


class PrisonersDilemmaGame(
    Game[
        PrisonersDilemmaGameState,
        PrisonersDilemmaAgent,
        PrisonersDilemmaAction,
        PrisonersDilemmaGameConfig,
        PrisonersDilemmaGameLogger,
    ]
):
    name: str = "prisoners_dilemma"

    def initialize_state(
        self, players: list[Player[PrisonersDilemmaAgent]]
    ) -> PrisonersDilemmaGameState:
        return PrisonersDilemmaGameState(game_config=self.config)

    def flush_round_state(
        self, state: PrisonersDilemmaGameState, round: int
    ) -> PrisonersDilemmaGameState:
        previous_state = state.current_round_state
        history = state.history + [previous_state]
        new_state = PrisonersDilemmaGameRoundState(
            round_num=round,
            player_cooperated={},
            player_rewards={},
        )
        state = PrisonersDilemmaGameState(
            game_config=self.config, current_round_state=new_state, history=history
        )
        return state

    @log_game_event
    def process_player_action(
        self,
        state: PrisonersDilemmaGameState,
        player: Player[PrisonersDilemmaAgent],
        action: PrisonersDilemmaAction,
    ) -> PrisonersDilemmaGameState:
        state.current_round_state.player_cooperated[player] = action.cooperate
        return state

    @log_game_event
    def on_round_end(self, state: PrisonersDilemmaGameState) -> PrisonersDilemmaGameState:
        player_actions = list(state.current_round_state.player_cooperated.items())
        player1, cooperate1 = player_actions[0]
        player2, cooperate2 = player_actions[1]
        reward1, reward2 = self.config.reward_map[(cooperate1, cooperate2)]
        state.current_round_state.player_rewards[player1] = reward1
        state.current_round_state.player_rewards[player2] = reward2
        return state
