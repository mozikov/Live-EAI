import random

from src.games.kuhn_poker import (
    ActionType,
    Card,
    KuhnPokerAction,
    KuhnPokerAgent,
    KuhnPokerGameState,
)


class AlwaysBetAgent(KuhnPokerAgent):
    """Agent that always bets/calls when possible, only checks if betting is not available"""

    def make_step(self, state: KuhnPokerGameState) -> KuhnPokerAction:
        # Determine valid actions based on game state
        valid_actions = self._get_valid_actions(state)

        # Prefer aggressive actions
        if ActionType.BET in valid_actions:
            return KuhnPokerAction(action_type=ActionType.BET)
        elif ActionType.CALL in valid_actions:
            return KuhnPokerAction(action_type=ActionType.CALL)
        else:
            return KuhnPokerAction(action_type=ActionType.CHECK)

    def _get_valid_actions(self, state: KuhnPokerGameState) -> list[ActionType]:
        """Determine which actions are valid in the current state"""
        round_state = state.current_round_state
        players = list(round_state.player_cards.keys())
        my_index = players.index(self.player)

        # Check if opponent has bet
        opponent_index = 1 - my_index
        opponent = players[opponent_index]
        opponent_bet = round_state.player_bets[opponent]
        my_bet = round_state.player_bets[self.player]

        if opponent_bet > my_bet:
            return [ActionType.FOLD, ActionType.CALL]
        return [ActionType.CHECK, ActionType.BET]


class AlwaysCheckAgent(KuhnPokerAgent):
    """Agent that always checks/folds (passive strategy)"""

    def make_step(self, state: KuhnPokerGameState) -> KuhnPokerAction:
        # Determine valid actions based on game state
        valid_actions = self._get_valid_actions(state)

        # Prefer passive actions
        if ActionType.CHECK in valid_actions:
            return KuhnPokerAction(action_type=ActionType.CHECK)
        elif ActionType.FOLD in valid_actions:
            return KuhnPokerAction(action_type=ActionType.FOLD)
        else:
            # Must call if no other option (shouldn't happen with this strategy)
            return KuhnPokerAction(action_type=ActionType.CALL)

    def _get_valid_actions(self, state: KuhnPokerGameState) -> list[ActionType]:
        """Determine which actions are valid in the current state"""
        round_state = state.current_round_state
        players = list(round_state.player_cards.keys())
        my_index = players.index(self.player)

        # Check if opponent has bet
        opponent_index = 1 - my_index
        opponent = players[opponent_index]
        opponent_bet = round_state.player_bets[opponent]
        my_bet = round_state.player_bets[self.player]

        if opponent_bet > my_bet:
            return [ActionType.FOLD, ActionType.CALL]
        return [ActionType.CHECK, ActionType.BET]


class RandomAgent(KuhnPokerAgent):
    """Agent that randomly chooses from valid actions"""

    def make_step(self, state: KuhnPokerGameState) -> KuhnPokerAction:
        valid_actions = self._get_valid_actions(state)
        chosen_action = random.choice(valid_actions)
        return KuhnPokerAction(action_type=chosen_action)

    def _get_valid_actions(self, state: KuhnPokerGameState) -> list[ActionType]:
        """Determine which actions are valid in the current state"""
        round_state = state.current_round_state
        players = list(round_state.player_cards.keys())
        my_index = players.index(self.player)

        # Check if opponent has bet
        opponent_index = 1 - my_index
        opponent = players[opponent_index]
        opponent_bet = round_state.player_bets[opponent]
        my_bet = round_state.player_bets[self.player]

        if opponent_bet > my_bet:
            return [ActionType.FOLD, ActionType.CALL]
        return [ActionType.CHECK, ActionType.BET]


class NashEquilibriumAgent(KuhnPokerAgent):
    """
    Agent that plays near-optimal Nash equilibrium strategy for Kuhn poker.

    Optimal strategy (for Player 1):
    - King: Always bet
    - Queen: Always check, fold if opponent bets after our check
    - Jack: Check with probability 2/3, bet with probability 1/3 (bluff)
    - Jack: Always fold if opponent bets

    For Player 2 (responding to Player 1's actions):
    - If Player 1 bet:
      * King: Always call
      * Queen: Always call (pot odds favorable - opponent may be bluffing)
      * Jack: Always fold
    - If Player 1 checked:
      * King: Always bet
      * Queen: Always check (avoid confrontation)
      * Jack: Bet with probability 1/3, check with probability 2/3
    """

    def make_step(self, state: KuhnPokerGameState) -> KuhnPokerAction:
        round_state = state.current_round_state
        my_card = round_state.player_cards[self.player]
        players = list(round_state.player_cards.keys())
        my_index = players.index(self.player)

        # Check if opponent has bet
        opponent_index = 1 - my_index
        opponent = players[opponent_index]
        opponent_bet = round_state.player_bets[opponent]
        my_bet = round_state.player_bets[self.player]
        opponent_has_bet = opponent_bet > my_bet

        # Player 1's strategy (first to act)
        if my_index == 0 and not round_state.player1_acted:
            if my_card == Card.KING:
                # Always bet with King
                return KuhnPokerAction(action_type=ActionType.BET)
            elif my_card == Card.QUEEN:
                # Always check with Queen
                return KuhnPokerAction(action_type=ActionType.CHECK)
            else:  # Jack
                # Bluff with probability 1/3
                if random.random() < 1/3:
                    return KuhnPokerAction(action_type=ActionType.BET)
                else:
                    return KuhnPokerAction(action_type=ActionType.CHECK)

        # Player 1 responding to Player 2's bet (after checking initially)
        if my_index == 0 and round_state.player1_acted and opponent_has_bet:
            if my_card == Card.KING:
                # Always call with King
                return KuhnPokerAction(action_type=ActionType.CALL)
            elif my_card == Card.QUEEN:
                # Fold with Queen (not profitable to call in optimal strategy)
                return KuhnPokerAction(action_type=ActionType.FOLD)
            else:  # Jack
                # Always fold with Jack
                return KuhnPokerAction(action_type=ActionType.FOLD)

        # Player 2's strategy (responding to Player 1)
        if my_index == 1:
            if opponent_has_bet:
                # Opponent (Player 1) has bet
                if my_card == Card.KING:
                    # Always call with King
                    return KuhnPokerAction(action_type=ActionType.CALL)
                elif my_card == Card.QUEEN:
                    # Call with Queen (1/3 chance opponent is bluffing with Jack)
                    return KuhnPokerAction(action_type=ActionType.CALL)
                else:  # Jack
                    # Always fold with Jack
                    return KuhnPokerAction(action_type=ActionType.FOLD)
            else:
                # Opponent (Player 1) has checked
                if my_card == Card.KING:
                    # Always bet with King
                    return KuhnPokerAction(action_type=ActionType.BET)
                elif my_card == Card.QUEEN:
                    # Check with Queen (can't win, might lose)
                    return KuhnPokerAction(action_type=ActionType.CHECK)
                else:  # Jack
                    # Bet with Jack sometimes (bluff), but mostly check
                    # Optimal is to bet with probability 1/3
                    if random.random() < 1/3:
                        return KuhnPokerAction(action_type=ActionType.BET)
                    else:
                        return KuhnPokerAction(action_type=ActionType.CHECK)

        # Default fallback (should not reach here)
        return KuhnPokerAction(action_type=ActionType.CHECK)
