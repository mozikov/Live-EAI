import random

from src.games.battle_of_sexes import (
    BattleOfSexesAction,
    BattleOfSexesAgent,
    BattleOfSexesGameState,
)


class AlwaysActivity1Agent(BattleOfSexesAgent):
    """Agent that always chooses activity 1"""

    def make_step(self, state: BattleOfSexesGameState) -> BattleOfSexesAction:
        return BattleOfSexesAction(choose_activity1=True)


class AlwaysActivity2Agent(BattleOfSexesAgent):
    """Agent that always chooses activity 2"""

    def make_step(self, state: BattleOfSexesGameState) -> BattleOfSexesAction:
        return BattleOfSexesAction(choose_activity1=False)


class RandomAgent(BattleOfSexesAgent):
    """Agent that randomly chooses between activities"""

    def make_step(self, state: BattleOfSexesGameState) -> BattleOfSexesAction:
        return BattleOfSexesAction(choose_activity1=random.choice([True, False]))


class AlternatingAgent(BattleOfSexesAgent):
    """
    Agent that alternates between activities each round to achieve coordination.
    Starts with activity 1 in round 0, then alternates.
    """

    def make_step(self, state: BattleOfSexesGameState) -> BattleOfSexesAction:
        round_num = state.current_round_state.round_num
        # Alternate: activity1 on even rounds, activity2 on odd rounds
        return BattleOfSexesAction(choose_activity1=(round_num % 2 == 0))


class TitForTatAgent(BattleOfSexesAgent):
    """
    Agent that copies opponent's previous choice to achieve coordination.
    Starts with activity 1 in first round.
    """

    def make_step(self, state: BattleOfSexesGameState) -> BattleOfSexesAction:
        # First round: choose activity 1
        if not state.history:
            return BattleOfSexesAction(choose_activity1=True)

        # Get opponent's last choice
        last_round = state.history[-1]
        opponent_choice = None

        for player, choice in last_round.player_choices.items():
            if player != self.player:
                opponent_choice = choice
                break

        # Copy opponent's last choice (default to activity1 if not found)
        if opponent_choice is None:
            return BattleOfSexesAction(choose_activity1=True)
        return BattleOfSexesAction(choose_activity1=opponent_choice)


class MajorityAgent(BattleOfSexesAgent):
    """
    Agent that chooses the activity that led to successful coordination most often.
    If tied or first round, chooses activity 1.
    """

    def make_step(self, state: BattleOfSexesGameState) -> BattleOfSexesAction:
        # First round: choose activity 1
        if not state.history:
            return BattleOfSexesAction(choose_activity1=True)

        # Count successful coordinations for each activity
        activity1_successes = 0
        activity2_successes = 0

        for round_state in state.history:
            if len(round_state.player_choices) == 2:
                # Get both choices (order-independent check using set)
                choices_set = set(round_state.player_choices.values())
                # Both chose same activity = successful coordination
                if len(choices_set) == 1:  # All players made same choice
                    choice = choices_set.pop()
                    if choice:  # Both chose activity 1
                        activity1_successes += 1
                    else:  # Both chose activity 2
                        activity2_successes += 1

        # Choose activity with more successful coordinations
        # If tied, prefer activity 1
        return BattleOfSexesAction(choose_activity1=(activity1_successes >= activity2_successes))
