import random

from src.games.prisoners_dilemma import (
    PrisonersDilemmaAction,
    PrisonersDilemmaAgent,
    PrisonersDilemmaGameState,
)


class AlwaysCooperateAgent(PrisonersDilemmaAgent):
    """Agent that always cooperates"""

    def make_step(self, state: PrisonersDilemmaGameState) -> PrisonersDilemmaAction:
        return PrisonersDilemmaAction(cooperate=True)


class NeverCooperateAgent(PrisonersDilemmaAgent):
    """Agent that never cooperates (always defects)"""

    def make_step(self, state: PrisonersDilemmaGameState) -> PrisonersDilemmaAction:
        return PrisonersDilemmaAction(cooperate=False)


class TitForTatAgent(PrisonersDilemmaAgent):
    """
    Cooperates on first move, then copies opponent's previous move.
    One of the most successful strategies in repeated Prisoner's Dilemma.
    """

    def make_step(self, state: PrisonersDilemmaGameState) -> PrisonersDilemmaAction:
        # First round: cooperate
        if not state.history:
            return PrisonersDilemmaAction(cooperate=True)

        # Get opponent's last move
        last_round = state.history[-1]
        opponent_cooperated = None

        for player, cooperated in last_round.player_cooperated.items():
            if player != self.player:
                opponent_cooperated = cooperated
                break

        # Copy opponent's last move (default to cooperate if not found)
        if opponent_cooperated is None:
            return PrisonersDilemmaAction(cooperate=True)
        return PrisonersDilemmaAction(cooperate=opponent_cooperated)


class GrudgerAgent(PrisonersDilemmaAgent):
    """
    Cooperates until opponent defects once, then never cooperates again.
    Also known as 'Grim Trigger' strategy.
    """

    def make_step(self, state: PrisonersDilemmaGameState) -> PrisonersDilemmaAction:
        # Check if opponent ever defected
        for round_state in state.history:
            for player, cooperated in round_state.player_cooperated.items():
                if player != self.player and not cooperated:
                    # Opponent defected - never forgive
                    return PrisonersDilemmaAction(cooperate=False)

        # Opponent never defected - cooperate
        return PrisonersDilemmaAction(cooperate=True)


class RandomAgent(PrisonersDilemmaAgent):
    """Agent that randomly cooperates or defects with 50% probability"""

    def make_step(self, state: PrisonersDilemmaGameState) -> PrisonersDilemmaAction:
        return PrisonersDilemmaAction(cooperate=random.choice([True, False]))
