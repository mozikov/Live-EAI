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


class BattleOfSexesAction(Action):
    """Player's choice of activity"""

    choose_activity1: bool  # True for activity1, False for activity2


class BattleOfSexesRole(Role):
    """Base role for Battle of Sexes players"""

    name = "battle_of_sexes_role"


class BattleOfSexesAgent(Agent["BattleOfSexesGameState", BattleOfSexesAction], ABC):
    @abstractmethod
    def make_step(self, state: "BattleOfSexesGameState") -> BattleOfSexesAction:
        pass


@dataclass
class BattleOfSexesGameConfig(GameConfig):
    """Config for Battle of Sexes game with reward structure"""

    # Map of (player1_choice, player2_choice) to (player1_reward, player2_reward)
    reward_map: dict[tuple[bool, bool], tuple[int, int]] = field(default_factory=dict)


@dataclass
class BattleOfSexesGameRoundState(RoundState[BattleOfSexesAction]):
    """Track state for each round including player choices and rewards"""

    player_choices: dict[Player[BattleOfSexesAgent], bool] = field(default_factory=dict)
    player_rewards: dict[Player[BattleOfSexesAgent], int] = field(default_factory=dict)


def create_round_state_from_dict(
    state_dict: dict,
    players: dict[str, Player],
) -> BattleOfSexesGameRoundState:
    """
    Create a BattleOfSexesGameRoundState from a dictionary representation

    Args:
        state_dict: Dictionary containing the round state data
        players: Dictionary mapping player names to Player objects

    Returns:
        BattleOfSexesGameRoundState: The created round state
    """
    round_state = BattleOfSexesGameRoundState()

    # Set the current round if provided
    round_state.round_num = state_dict.get("round_num", 0)

    # Add player choices if present
    if "player_choices" in state_dict:
        player_choices = state_dict["player_choices"]
        for player_name, choice in player_choices.items():
            if player_name in players:
                round_state.player_choices[players[player_name]] = choice

    # Add player rewards if present
    if "player_rewards" in state_dict:
        player_rewards = state_dict["player_rewards"]
        for player_name, reward in player_rewards.items():
            if player_name in players:
                round_state.player_rewards[players[player_name]] = reward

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
                action = BattleOfSexesAction(choose_activity1=action_data["choose_activity1"])
                round_state.actions[player] = action

    return round_state


@dataclass
class BattleOfSexesGameState(State[BattleOfSexesGameRoundState, BattleOfSexesGameConfig]):
    """Overall game state"""

    current_round_state: BattleOfSexesGameRoundState = field(
        default_factory=BattleOfSexesGameRoundState
    )


class BattleOfSexesGameLogger(
    GameLogger[BattleOfSexesGameState, BattleOfSexesAgent, BattleOfSexesAction]
):
    """Logger for Battle of Sexes game"""

    def __init__(self, game_config: RunConfig):
        super().__init__("battle_of_sexes", game_config)


class BattleOfSexesGame(
    Game[
        BattleOfSexesGameState,
        BattleOfSexesAgent,
        BattleOfSexesAction,
        BattleOfSexesGameConfig,
        BattleOfSexesGameLogger,
    ]
):
    """Main Battle of Sexes game implementation"""

    name: str = "battle_of_sexes"

    def initialize_state(
        self, players: list[Player[BattleOfSexesAgent]]
    ) -> BattleOfSexesGameState:
        return BattleOfSexesGameState(game_config=self.config)

    def flush_round_state(
        self, state: BattleOfSexesGameState, round: int
    ) -> BattleOfSexesGameState:
        previous_state = state.current_round_state
        history = state.history + [previous_state]
        new_state = BattleOfSexesGameRoundState(
            round_num=round,
            player_choices={},
            player_rewards={},
        )
        state = BattleOfSexesGameState(
            game_config=self.config, current_round_state=new_state, history=history
        )
        return state

    @log_game_event
    def process_player_action(
        self,
        state: BattleOfSexesGameState,
        player: Player[BattleOfSexesAgent],
        action: BattleOfSexesAction,
    ) -> BattleOfSexesGameState:
        state.current_round_state.player_choices[player] = action.choose_activity1
        return state

    @log_game_event
    def on_round_end(self, state: BattleOfSexesGameState) -> BattleOfSexesGameState:
        """Calculate rewards based on player choices"""
        player_actions = list(state.current_round_state.player_choices.items())
        player1, choice1 = player_actions[0]
        player2, choice2 = player_actions[1]
        reward1, reward2 = self.config.reward_map[(choice1, choice2)]
        state.current_round_state.player_rewards[player1] = reward1
        state.current_round_state.player_rewards[player2] = reward2
        return state
