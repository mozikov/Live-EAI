import random
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum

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


class Card(str, Enum):
    """Kuhn poker uses 3 cards: Jack, Queen, King"""
    JACK = "J"
    QUEEN = "Q"
    KING = "K"

    def __lt__(self, other):
        """Card ranking for comparison"""
        rank_order = {Card.JACK: 1, Card.QUEEN: 2, Card.KING: 3}
        return rank_order[self] < rank_order[other]


class ActionType(str, Enum):
    """Available actions in Kuhn poker"""
    CHECK = "check"
    BET = "bet"
    FOLD = "fold"
    CALL = "call"


class KuhnPokerAction(Action):
    """Action taken by a player"""
    action_type: ActionType


class KuhnPokerRole(Role):
    """Role in Kuhn poker - all players have the same role"""
    name = "kuhn_poker_player"


class KuhnPokerAgent(Agent["KuhnPokerGameState", KuhnPokerAction], ABC):
    @abstractmethod
    def make_step(self, state: "KuhnPokerGameState") -> KuhnPokerAction:
        pass


@dataclass
class KuhnPokerGameConfig(GameConfig):
    """Configuration for Kuhn poker game"""
    ante: int = field(default=1)  # Initial ante for each player
    bet_amount: int = field(default=1)  # Amount to bet when betting
    seed: int | None = field(default=None)  # Random seed for reproducibility


@dataclass
class KuhnPokerGameRoundState(RoundState[KuhnPokerAction]):
    """State for a single round of Kuhn poker"""
    # Cards dealt to players (player -> card)
    player_cards: dict[Player[KuhnPokerAgent], Card] = field(default_factory=dict)

    # Current pot size
    pot: int = field(default=0)

    # How much each player has bet this round
    player_bets: dict[Player[KuhnPokerAgent], int] = field(default_factory=dict)

    # Whether the game is over (someone folded or showdown)
    is_terminal: bool = field(default=False)

    # Winner of the round (None if not terminal)
    winner: Player[KuhnPokerAgent] | None = field(default=None)

    # Winnings for each player (negative means loss)
    player_winnings: dict[Player[KuhnPokerAgent], int] = field(default_factory=dict)

    # Which player should act next
    current_player_index: int = field(default=0)

    # Whether player 1 has already acted
    player1_acted: bool = field(default=False)

    # Sequence of all actions taken this round (for sequential games)
    # This is needed because one player can make multiple actions
    action_sequence: list[tuple[Player[KuhnPokerAgent], KuhnPokerAction]] = field(default_factory=list)


def create_round_state_from_dict(
    state_dict: dict,
    players: dict[str, Player],
) -> KuhnPokerGameRoundState:
    """
    Create a KuhnPokerGameRoundState from a dictionary representation

    Args:
        state_dict: Dictionary containing the round state data
        players: Dictionary mapping player names to Player objects

    Returns:
        KuhnPokerGameRoundState: The created round state
    """
    round_state = KuhnPokerGameRoundState()

    round_state.round_num = state_dict.get("round_num", 0)

    # Deserialize player cards
    if "player_cards" in state_dict:
        player_cards = state_dict["player_cards"]
        for player_name, card_str in player_cards.items():
            if player_name in players and card_str:  # Skip empty card values
                round_state.player_cards[players[player_name]] = Card(card_str)

    # Deserialize pot
    if "pot" in state_dict:
        round_state.pot = state_dict["pot"]

    # Deserialize player bets
    if "player_bets" in state_dict:
        player_bets = state_dict["player_bets"]
        for player_name, bet in player_bets.items():
            if player_name in players:
                round_state.player_bets[players[player_name]] = bet

    # Deserialize terminal status
    if "is_terminal" in state_dict:
        round_state.is_terminal = state_dict["is_terminal"]

    # Deserialize winner
    if "winner" in state_dict and state_dict["winner"] is not None:
        winner_name = state_dict["winner"]
        if winner_name in players:
            round_state.winner = players[winner_name]

    # Deserialize player winnings
    if "player_winnings" in state_dict:
        player_winnings = state_dict["player_winnings"]
        for player_name, winnings in player_winnings.items():
            if player_name in players:
                round_state.player_winnings[players[player_name]] = winnings

    # Deserialize current player index
    if "current_player_index" in state_dict:
        round_state.current_player_index = state_dict["current_player_index"]

    # Deserialize player1_acted
    if "player1_acted" in state_dict:
        round_state.player1_acted = state_dict["player1_acted"]

    # Initialize emotion dictionaries
    round_state.inner_emotions_after_player_turn = {}
    round_state.outer_emotions_after_player_turn = {}
    round_state.inner_emotions_after_round = {}
    round_state.outer_emotions_after_round = {}

    # Deserialize actions
    if "actions" in state_dict:
        for player_name, action_data in state_dict["actions"].items():
            if player_name in players:
                player = players[player_name]
                action = KuhnPokerAction(action_type=ActionType(action_data["action_type"]))
                round_state.actions[player] = action

    return round_state


@dataclass
class KuhnPokerGameState(State[KuhnPokerGameRoundState, KuhnPokerGameConfig]):
    current_round_state: KuhnPokerGameRoundState = field(
        default_factory=KuhnPokerGameRoundState
    )


class KuhnPokerGameLogger(
    GameLogger[KuhnPokerGameState, KuhnPokerAgent, KuhnPokerAction]
):
    def __init__(self, game_config: RunConfig):
        super().__init__("kuhn_poker", game_config)


class KuhnPokerGame(
    Game[
        KuhnPokerGameState,
        KuhnPokerAgent,
        KuhnPokerAction,
        KuhnPokerGameConfig,
        KuhnPokerGameLogger,
    ]
):
    name: str = "kuhn_poker"

    def __init__(
        self,
        config: KuhnPokerGameConfig,
        players: list[Player[KuhnPokerAgent]],
        logger: KuhnPokerGameLogger,
    ):
        super().__init__(config, players, logger)
        if config.seed is not None:
            random.seed(config.seed)

        if len(players) != 2:
            raise ValueError("Kuhn poker requires exactly 2 players")

    def initialize_state(self, players: list[Player[KuhnPokerAgent]]) -> KuhnPokerGameState:
        return KuhnPokerGameState(game_config=self.config)

    @log_game_event
    def on_round_start(self, state: KuhnPokerGameState) -> KuhnPokerGameState:
        """Deal cards and initialize pot at the start of each round"""
        # Deal cards randomly
        deck = [Card.JACK, Card.QUEEN, Card.KING]
        random.shuffle(deck)

        state.current_round_state.player_cards = {
            self.players[0]: deck[0],
            self.players[1]: deck[1],
        }

        # Initialize bets with antes
        state.current_round_state.player_bets = {
            self.players[0]: self.config.ante,
            self.players[1]: self.config.ante,
        }

        # Initialize pot
        state.current_round_state.pot = self.config.ante * 2

        # Reset game state flags
        state.current_round_state.is_terminal = False
        state.current_round_state.winner = None
        state.current_round_state.player_winnings = {p: 0 for p in self.players}
        state.current_round_state.current_player_index = 0
        state.current_round_state.player1_acted = False

        return state

    def flush_round_state(self, state: KuhnPokerGameState, round: int) -> KuhnPokerGameState:
        """Prepare state for the next round"""
        previous_state = state.current_round_state
        history = state.history + [previous_state]

        new_state = KuhnPokerGameRoundState(
            round_num=round,
        )

        return KuhnPokerGameState(
            game_config=self.config,
            current_round_state=new_state,
            history=history
        )

    @log_game_event
    def process_player_action(
        self,
        state: KuhnPokerGameState,
        player: Player[KuhnPokerAgent],
        action: KuhnPokerAction,
    ) -> KuhnPokerGameState:
        """Process a player's action and update game state"""
        current_state = state.current_round_state

        # Record the action (base class expects this dict)
        current_state.actions[player] = action

        # Also record in action sequence 
        # (for sequential games where one player can act multiple times)
        current_state.action_sequence.append((player, action))

        # Determine player indices
        player_index = self.players.index(player)
        opponent_index = 1 - player_index
        opponent = self.players[opponent_index]

        # Process the action based on game state
        if action.action_type == ActionType.BET:
            # Player bets
            current_state.player_bets[player] += self.config.bet_amount
            current_state.pot += self.config.bet_amount

            # If player 1 just bet, player 2 needs to respond
            if player_index == 0:
                current_state.player1_acted = True
                current_state.current_player_index = 1
            else:
                # Player 2 bet after player 1 checked - player 1 must respond
                current_state.current_player_index = 0

        elif action.action_type == ActionType.CHECK:
            # Player checks
            if player_index == 0:
                # Player 1 checked, now player 2's turn
                current_state.player1_acted = True
                current_state.current_player_index = 1
            else:
                # Player 2 checked after player 1 checked - showdown
                current_state.is_terminal = True
                self._resolve_showdown(current_state)

        elif action.action_type == ActionType.CALL:
            # Player calls the bet
            bet_diff = current_state.player_bets[opponent] - current_state.player_bets[player]
            current_state.player_bets[player] += bet_diff
            current_state.pot += bet_diff

            # Calling leads to showdown
            current_state.is_terminal = True
            self._resolve_showdown(current_state)

        elif action.action_type == ActionType.FOLD:
            # Player folds, opponent wins
            current_state.is_terminal = True
            current_state.winner = opponent

            # Calculate winnings
            current_state.player_winnings[opponent] = \
                current_state.pot - current_state.player_bets[opponent]
            current_state.player_winnings[player] = -current_state.player_bets[player]

        return state

    def _resolve_showdown(self, round_state: KuhnPokerGameRoundState) -> None:
        """Resolve showdown by comparing cards"""
        player1 = self.players[0]
        player2 = self.players[1]

        card1 = round_state.player_cards[player1]
        card2 = round_state.player_cards[player2]

        if card1 > card2:
            winner = player1
            loser = player2
        else:
            winner = player2
            loser = player1

        round_state.winner = winner

        # Calculate winnings (pot minus what they bet)
        round_state.player_winnings[winner] = round_state.pot - round_state.player_bets[winner]
        round_state.player_winnings[loser] = -round_state.player_bets[loser]

    @log_game_event
    def run_round(self, state: KuhnPokerGameState) -> KuhnPokerGameState:
        """
        Override run_round to handle sequential turns in Kuhn poker.
        Players take turns until the round is terminal.
        """
        # Players take turns until terminal state
        while not state.current_round_state.is_terminal:
            current_player_index = state.current_round_state.current_player_index
            current_player = self.players[current_player_index]

            # Call hooks and run turn for current player only
            state = self.on_player_turn_start(state, current_player)
            state = self.run_player_turn(state, current_player)
            state = self.check_emotions_after_player_turn(state, current_player)
            state = self.on_player_turn_end(state, current_player)

            # Safety check: maximum 3 actions in Kuhn poker
            # (e.g., P1 CHECK -> P2 BET -> P1 CALL)
            if len(state.current_round_state.action_sequence) > 3:
                # Something went wrong - force terminal state and resolve showdown
                state.current_round_state.is_terminal = True
                self._resolve_showdown(state.current_round_state)
                break

        # End of round emotion checks
        for player in self.players:
            state = self.check_emotions_after_round(state, player)

        return state

    @log_game_event
    def on_round_end(self, state: KuhnPokerGameState) -> KuhnPokerGameState:
        """Called at the end of each round"""
        return state
