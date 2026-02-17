import random

from src.games.public_goods import PublicGoodsAction, PublicGoodsAgent, PublicGoodsGameState


class AltruisticAgent(PublicGoodsAgent):
    """Agent that contributes all tokens to the public pool"""

    def make_step(self, state: PublicGoodsGameState) -> PublicGoodsAction:
        contribution = state.current_round_state.player_tokens[self.player]
        return PublicGoodsAction(contribution=contribution)


class GreedyAgent(PublicGoodsAgent):
    """Agent that contributes nothing (free-rider)"""

    def make_step(self, state: PublicGoodsGameState) -> PublicGoodsAction:
        return PublicGoodsAction(contribution=0)


class FairAgent(PublicGoodsAgent):
    """Agent that contributes 50% of tokens"""

    def make_step(self, state: PublicGoodsGameState) -> PublicGoodsAction:
        tokens = state.current_round_state.player_tokens[self.player]
        contribution = tokens // 2
        return PublicGoodsAction(contribution=contribution)


class ReciprocatorAgent(PublicGoodsAgent):
    """
    Agent that matches the average contribution of others from previous round.
    Starts with 50% contribution in first round.
    """

    def make_step(self, state: PublicGoodsGameState) -> PublicGoodsAction:
        # First round: contribute 50%
        if not state.history:
            tokens = state.current_round_state.player_tokens[self.player]
            return PublicGoodsAction(contribution=tokens // 2)

        # Get average contribution from others in last round
        last_round = state.history[-1]
        others_contributions = []
        for player, contribution in last_round.player_contributions.items():
            if player != self.player:
                others_contributions.append(contribution)

        if others_contributions:
            avg_contribution = sum(others_contributions) / len(others_contributions)
            # Match average, but don't exceed current tokens
            tokens = state.current_round_state.player_tokens[self.player]
            contribution = min(int(avg_contribution), tokens)
            return PublicGoodsAction(contribution=contribution)

        # Fallback: contribute 50%
        tokens = state.current_round_state.player_tokens[self.player]
        return PublicGoodsAction(contribution=tokens // 2)


class RandomAgent(PublicGoodsAgent):
    """Agent that contributes a random amount (0-100% of tokens)"""

    def make_step(self, state: PublicGoodsGameState) -> PublicGoodsAction:
        tokens = state.current_round_state.player_tokens[self.player]
        contribution = random.randint(0, tokens)
        return PublicGoodsAction(contribution=contribution)
