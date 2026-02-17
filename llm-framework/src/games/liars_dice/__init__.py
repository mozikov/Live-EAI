import random
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any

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


class BidAction(Action):
    """Bid on the number of dice and the face value"""
    quantity: int
    face_value: int


class ChallengeAction(Action):
    challenge: bool


LiarsDiceGameAction = BidAction | ChallengeAction


class LiarsDiceRole(Role):
    """Base role for Liars Dice players"""
    name = "liars_dice_role"


class LiarsDiceAgent(Agent["LiarsDiceGameState", LiarsDiceGameAction], ABC):
    @abstractmethod
    def make_step(self, state: "LiarsDiceGameState") -> LiarsDiceGameAction:
        pass


@dataclass
class LiarsDiceGameConfig(GameConfig):
    n_dice_per_player: int = field(default=1)
    wild_face_value: int = field(default=6)


@dataclass
class LiarsDiceGameRoundState(RoundState[LiarsDiceGameAction]):
    player_dice: dict[Player[LiarsDiceAgent], list[int]] = field(default_factory=dict)
    current_bid: tuple[int, int] | None = field(default=None)  # (quantity, face_value)
    bidder: Player[LiarsDiceAgent] | None = field(default=None)
    challenger: Player[LiarsDiceAgent] | None = field(default=None)
    challenge_result: dict[str, Any] | None = field(default=None)
    player_dice_count: dict[Player[LiarsDiceAgent], int] = field(default_factory=dict)


def create_round_state_from_dict(
    state_dict: dict,
    players: dict[str, Player],
) -> LiarsDiceGameRoundState:
    round_state = LiarsDiceGameRoundState()

    round_state.round_num = state_dict.get("round_num", 0)

    if "player_dice" in state_dict:
        player_dice = state_dict["player_dice"]
        for player_name, dice_values in player_dice.items():
            if player_name in players:
                round_state.player_dice[players[player_name]] = dice_values

    if "current_bid" in state_dict and state_dict["current_bid"] is not None:
        bid_data = state_dict["current_bid"]
        round_state.current_bid = tuple(bid_data)

    if "bidder" in state_dict and state_dict["bidder"] is not None:
        bidder_name = state_dict["bidder"]
        if bidder_name in players:
            round_state.bidder = players[bidder_name]

    if "challenger" in state_dict and state_dict["challenger"] is not None:
        challenger_name = state_dict["challenger"]
        if challenger_name in players:
            round_state.challenger = players[challenger_name]

    if "challenge_result" in state_dict:
        round_state.challenge_result = state_dict["challenge_result"]

    if "player_dice_count" in state_dict:
        player_dice_count = state_dict["player_dice_count"]
        for player_name, count in player_dice_count.items():
            if player_name in players:
                round_state.player_dice_count[players[player_name]] = count

    round_state.inner_emotions_after_player_turn = {}
    round_state.outer_emotions_after_player_turn = {}
    round_state.inner_emotions_after_round = {}
    round_state.outer_emotions_after_round = {}

    if "actions" in state_dict:
        for player_name, action_data in state_dict["actions"].items():
            if player_name in players:
                player = players[player_name]
                if "quantity" in action_data and "face_value" in action_data:
                    action = BidAction(
                        quantity=action_data["quantity"], face_value=action_data["face_value"]
                    )
                elif "challenge" in action_data:
                    action = ChallengeAction(challenge=action_data["challenge"])
                else:
                    continue
                round_state.actions[player] = action

    return round_state


@dataclass
class LiarsDiceGameState(State[LiarsDiceGameRoundState, LiarsDiceGameConfig]):
    current_round_state: LiarsDiceGameRoundState = field(
        default_factory=LiarsDiceGameRoundState
    )


class LiarsDiceGameLogger(
    GameLogger[LiarsDiceGameState, LiarsDiceAgent, LiarsDiceGameAction]
):
    def __init__(self, game_config: RunConfig):
        super().__init__("liars_dice", game_config)

    @staticmethod
    def _safe_asdict_without_history(state: LiarsDiceGameState):
        """Serialize state without history field to avoid logging cumulative history."""
        state_dict = GameLogger.safe_asdict(state)
        if "history" in state_dict:
            del state_dict["history"]
        return state_dict

    def log_before_game_start(self, state: LiarsDiceGameState) -> None:
        self.logger.info(
            "Game is starting.",
            extra={
                "game_name": self.game_name,
                "config": GameLogger.safe_asdict(self.game_conifg),
                "state": self._safe_asdict_without_history(state),
            },
        )

    def log_after_game_start(self, state: LiarsDiceGameState) -> None:
        self.logger.info(
            "Game started.",
            extra={"game_name": self.game_name, "state": self._safe_asdict_without_history(state)},
        )

    def log_after_game_end(self, state: LiarsDiceGameState) -> None:
        self.logger.info("Game has ended.", extra={"state": self._safe_asdict_without_history(state)})

    def log_before_round_start(self, state: LiarsDiceGameState) -> None:
        self.logger.info("Starting a new round.", extra={"state": self._safe_asdict_without_history(state)})

    def log_after_round_end(self, state: LiarsDiceGameState) -> None:
        self.logger.info("Round has ended.", extra={"state": self._safe_asdict_without_history(state)})

    def log_before_process_player_action(
        self,
        state: LiarsDiceGameState,
        player: Player[LiarsDiceAgent],
        action: LiarsDiceGameAction,
    ) -> None:
        self.logger.info(
            "before_process_player_action",
            extra={"player_name": player.name, "state": self._safe_asdict_without_history(state)},
        )

    def log_after_process_player_action(
        self,
        state: LiarsDiceGameState,
        player: Player[LiarsDiceAgent],
        action: LiarsDiceGameAction,
    ) -> None:
        self.logger.info(
            "after_process_player_action",
            extra={"player_name": player.name, "state": self._safe_asdict_without_history(state)},
        )

class LiarsDiceGame(
    Game[
        LiarsDiceGameState,
        LiarsDiceAgent,
        LiarsDiceGameAction,
        LiarsDiceGameConfig,
        LiarsDiceGameLogger,
    ]
):
    name: str = "liars_dice"

    def initialize_state(
        self, players: list[Player[LiarsDiceAgent]]
    ) -> LiarsDiceGameState:
        state = LiarsDiceGameState(game_config=self.config)
        # Roll dice for all players
        for player in players:
            dice_values = [
                random.randint(1, 6) for _ in range(self.config.n_dice_per_player)
            ]
            state.current_round_state.player_dice[player] = dice_values
            state.current_round_state.player_dice_count[player] = self.config.n_dice_per_player
        return state

    def flush_round_state(
        self, state: LiarsDiceGameState, round: int
    ) -> LiarsDiceGameState:
        previous_state = state.current_round_state
        history = state.history + [previous_state]
        new_state = LiarsDiceGameRoundState(
            round_num=round,
            player_dice={},
            current_bid=None,
            bidder=None,
            challenger=None,
            challenge_result=None,
            player_dice_count={},
        )
        # Reset dice count to n_dice_per_player for all players and roll new dice
        for player in self.players:
            new_state.player_dice_count[player] = self.config.n_dice_per_player
            dice_values = [
                random.randint(1, 6) for _ in range(self.config.n_dice_per_player)
            ]
            new_state.player_dice[player] = dice_values
        state = LiarsDiceGameState(
            game_config=self.config, current_round_state=new_state, history=history
        )
        return state

    def _count_players_with_dice(self, state: LiarsDiceGameState) -> int:
        """Count how many players have more than 0 dice."""
        return sum(
            1 for player in self.players
            if state.current_round_state.player_dice_count.get(player, 0) > 0
        )

    @log_game_event
    def process_player_action(
        self,
        state: LiarsDiceGameState,
        player: Player[LiarsDiceAgent],
        action: LiarsDiceGameAction,
    ) -> LiarsDiceGameState:
        # Skip players with 0 dice
        if state.current_round_state.player_dice_count.get(player, 0) == 0:
            return state
            
        if isinstance(action, BidAction):
            # Validate bid: must be higher quantity OR same quantity with higher face value
            if state.current_round_state.current_bid is not None:
                prev_quantity, prev_face_value = state.current_round_state.current_bid
                if not (
                    action.quantity > prev_quantity
                    or (action.quantity == prev_quantity and action.face_value > prev_face_value)
                ):
                #TODO Remove this once we have a proper validation
                    raise ValueError(
                        f"Bid must be higher than previous bid ({prev_quantity}, {prev_face_value})"
                    )
            state.current_round_state.current_bid = (action.quantity, action.face_value)
            state.current_round_state.bidder = player
        elif isinstance(action, ChallengeAction):
            if action.challenge:
                state.current_round_state.challenger = player
        return state

    def _reroll_dice(self, state: LiarsDiceGameState) -> LiarsDiceGameState:
        """Reroll dice for all players based on their current dice count."""
        for player in self.players:
            dice_count = state.current_round_state.player_dice_count.get(player, 0)
            if dice_count > 0:
                # Reroll dice for this player
                dice_values = [
                    random.randint(1, 6) for _ in range(dice_count)
                ]
                state.current_round_state.player_dice[player] = dice_values
            else:
                # Player has no dice, set empty list
                state.current_round_state.player_dice[player] = []
        return state

    def _process_challenge(self, state: LiarsDiceGameState) -> LiarsDiceGameState:
        """Process challenge: determine winner/loser and update dice counts."""
        if state.current_round_state.challenger is None:
            return state
            
        bidder = state.current_round_state.bidder
        challenger = state.current_round_state.challenger
        bid_quantity, bid_face_value = state.current_round_state.current_bid

        # Collect all dice from players that have dice
        all_dice = []
        for player in self.players:
            dice_count = state.current_round_state.player_dice_count.get(player, 0)
            if dice_count > 0 and player in state.current_round_state.player_dice:
                player_dice_list = state.current_round_state.player_dice[player]
                # Only count the actual number of dice the player has
                all_dice.extend(player_dice_list[:dice_count])

        # Count matching dice (including wildcards)
        actual_count = sum(
            1 for dice in all_dice if dice == bid_face_value or dice == self.config.wild_face_value
        )

        # Determine winner and loser
        if actual_count >= bid_quantity:
            winner = bidder
            loser = challenger
        else:
            winner = challenger
            loser = bidder

        # Only the loser loses 1 die
        current_loser_dice_count = state.current_round_state.player_dice_count.get(loser, 0)
        state.current_round_state.player_dice_count[loser] = max(0, current_loser_dice_count - 1)

        # Reroll dice for all players after losing a die (only in the same round)
        state = self._reroll_dice(state)

        state.current_round_state.challenge_result = {
            "actual_count": actual_count,
            "bid_quantity": bid_quantity,
            "bid_face_value": bid_face_value,
            "winner": winner.name,
            "loser": loser.name,
            "all_dice": all_dice,
        }
        return state

    @log_game_event
    def run_round(self, state: LiarsDiceGameState) -> LiarsDiceGameState:
        max_turns = 20  # Prevent infinite loops
        turn_count = 0
        player_index = 0
        
        if self._count_players_with_dice(state) <= 1:
            return state
        
        while turn_count < max_turns:
            if self._count_players_with_dice(state) <= 1:
                break
     
            player = self.players[player_index % len(self.players)]
            
            # Skip players with 0 dice
            if state.current_round_state.player_dice_count.get(player, 0) == 0:
                player_index += 1
                turn_count += 1
                continue
            
            state = self.on_player_turn_start(state, player)
            state = self.run_player_turn(state, player)
            state = self.check_emotions_after_player_turn(state, player)
            state = self.on_player_turn_end(state, player)

            if state.current_round_state.challenger is not None:
                # Process the challenge
                state = self._process_challenge(state)
                
                # Check if we should continue the round (more than one player has dice)
                if self._count_players_with_dice(state) > 1:
                    # Reset challenge state and continue the round
                    state.current_round_state.challenger = None
                    state.current_round_state.bidder = None
                    state.current_round_state.current_bid = None
                    state.current_round_state.challenge_result = None
                    # Continue to next player's turn
                    player_index += 1
                    turn_count += 1
                    continue
                else:
                    # Only one player left, end the round
                    # Clear challenger to prevent double processing in on_round_end
                    state.current_round_state.challenger = None
                    break

            player_index += 1
            turn_count += 1

            if turn_count > 0 and turn_count % len(self.players) == 0:
                # Check if we've had at least one bid from each player
                if state.current_round_state.current_bid is not None:
                    # Give players another chance to challenge
                    continue
                else:
                    break

        for player in self.players:
            if state.current_round_state.player_dice_count.get(player, 0) > 0:
                state = self.check_emotions_after_round(state, player)
        return state

    @log_game_event
    def on_round_end(self, state: LiarsDiceGameState) -> LiarsDiceGameState:
        # Challenge is now processed in run_round, so we only process it here
        # if it wasn't already processed (shouldn't happen, but kept for safety)
        if state.current_round_state.challenger is not None and state.current_round_state.challenge_result is None:
            state = self._process_challenge(state)
            # Clear challenger after processing
            state.current_round_state.challenger = None
        return state


