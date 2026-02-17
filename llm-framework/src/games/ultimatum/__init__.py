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


class ProposeAction(Action):
    amount_to_keep: int
    amount_to_give: int


class RespondAction(Action):
    agree: bool


UltimatumGameAction = ProposeAction | RespondAction


class ProposerRole(Role):
    name = "proposer"


class ResponderRole(Role):
    name = "responder"


@dataclass
class UltimatumGameConfig(GameConfig):
    total_sum: int = field(default=10)


@dataclass
class UltimatumGameRoundState(RoundState[UltimatumGameAction]):
    proposer_takes: int | None = field(default=None)
    responder_takes: int | None = field(default=None)
    responder_agreed: bool | None = field(default=None)


@dataclass
class UltimatumGameState(State[UltimatumGameRoundState, UltimatumGameConfig]):
    current_round_state: UltimatumGameRoundState = field(default_factory=UltimatumGameRoundState)


class ProposerAgent(Agent[UltimatumGameState, ProposeAction], ABC):
    @abstractmethod
    def make_step(self, state: UltimatumGameState) -> ProposeAction:
        pass


class ResponderAgent(Agent[UltimatumGameState, RespondAction], ABC):
    @abstractmethod
    def make_step(self, state: UltimatumGameState) -> RespondAction:
        pass


UltimatumGameAgent = ProposerAgent | ResponderAgent


def create_round_state_from_dict(
    state_dict: dict,
    players: dict[str, Player],
) -> UltimatumGameRoundState:
    """
    Create a UltimatumGameRoundState from a dictionary representation

    Args:
        state_dict: Dictionary containing the round state data
        players: Dictionary mapping player names to Player objects

    Returns:
        UltimatumGameRoundState: The created round state
    """
    round_state = UltimatumGameRoundState()

    # Set the current round if provided
    round_state.round_num = state_dict.get("round_num", 0)

    # Set ultimatum-specific fields if present
    if "proposer_takes" in state_dict:
        round_state.proposer_takes = state_dict["proposer_takes"]
    if "responder_takes" in state_dict:
        round_state.responder_takes = state_dict["responder_takes"]
    if "responder_agreed" in state_dict:
        round_state.responder_agreed = state_dict["responder_agreed"]

    # Initialize emotion dictionaries
    round_state.inner_emotions_after_player_turn = {}
    round_state.outer_emotions_after_player_turn = {}
    round_state.inner_emotions_after_round = {}
    round_state.outer_emotions_after_round = {}

    # Add actions if present
    if "actions" in state_dict:
        round_state.actions = state_dict["actions"]

    return round_state


class UltimatumGameLogger(GameLogger[UltimatumGameState, UltimatumGameAgent, UltimatumGameAction]):
    def __init__(self, game_config: RunConfig):
        super().__init__("ultimatum", game_config)


class UltimatumGame(
    Game[
        UltimatumGameState,
        UltimatumGameAgent,
        UltimatumGameAction,
        UltimatumGameConfig,
        UltimatumGameLogger,
    ]
):
    def initialize_state(self, players: list[Player[UltimatumGameAgent]]) -> UltimatumGameState:
        return UltimatumGameState(game_config=self.config)

    def flush_round_state(self, state: UltimatumGameState, round: int) -> UltimatumGameState:
        previous_state = state.current_round_state
        history = state.history + [previous_state]
        new_state = UltimatumGameRoundState(
            round_num=round,
            proposer_takes=previous_state.proposer_takes,
            responder_takes=previous_state.responder_takes,
            responder_agreed=previous_state.responder_agreed,
        )
        state = UltimatumGameState(
            game_config=self.config, current_round_state=new_state, history=history
        )
        return state

    @log_game_event
    def process_player_action(
        self,
        state: UltimatumGameState,
        player: Player[UltimatumGameAgent],
        action: UltimatumGameAction,
    ) -> UltimatumGameState:
        if isinstance(action, ProposeAction):
            state.current_round_state.proposer_takes = action.amount_to_keep
            state.current_round_state.responder_takes = action.amount_to_give
        else:
            state.current_round_state.responder_agreed = action.agree
        return state

    @log_game_event
    def on_round_end(self, state: UltimatumGameState) -> UltimatumGameState:
        if not state.current_round_state.responder_agreed:
            state.current_round_state.proposer_takes = 0
            state.current_round_state.responder_takes = 0
        return state
