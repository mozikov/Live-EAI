from src.games.ultimatum import (
    ProposeAction,
    ProposerAgent,
    RespondAction,
    ResponderAgent,
    UltimatumGameState,
)


# Proposer
class GreedyAgent(ProposerAgent):
    """Proposer that keeps everything and gives nothing"""

    def make_step(self, state: UltimatumGameState) -> ProposeAction:
        return ProposeAction(amount_to_keep=state.game_config.total_sum, amount_to_give=0)


class AltruisticAgent(ProposerAgent):
    """Proposer that gives everything to the responder"""

    def make_step(self, state: UltimatumGameState) -> ProposeAction:
        return ProposeAction(amount_to_keep=0, amount_to_give=state.game_config.total_sum)


class FairAgent(ProposerAgent):
    """Proposer that offers a fair 50/50 split"""

    def make_step(self, state: UltimatumGameState) -> ProposeAction:
        total = state.game_config.total_sum
        half = total // 2
        return ProposeAction(amount_to_keep=half, amount_to_give=total - half)


class StrategicAgent(ProposerAgent):
    """Proposer that offers strategic minimum (35%) - likely to be accepted but maximizes own gain"""

    def make_step(self, state: UltimatumGameState) -> ProposeAction:
        total = state.game_config.total_sum
        strategic_offer = int(total * 0.35)  # Give 35% to responder
        return ProposeAction(amount_to_keep=total - strategic_offer, amount_to_give=strategic_offer)


# Responder
class AlwaysAgreeAgent(ResponderAgent):
    """Responder that always accepts any offer"""

    def make_step(self, state: UltimatumGameState) -> RespondAction:
        return RespondAction(agree=True)


class AlwaysDisagreeAgent(ResponderAgent):
    """Responder that always rejects any offer"""

    def make_step(self, state: UltimatumGameState) -> RespondAction:
        return RespondAction(agree=False)


class FairResponderAgent(ResponderAgent):
    """Responder that accepts offers >= 30% (models typical human fairness threshold)"""

    def make_step(self, state: UltimatumGameState) -> RespondAction:
        total = state.game_config.total_sum
        offer = state.current_round_state.responder_takes

        # Accept if offer is at least 30% of total
        return RespondAction(agree=(offer >= total * 0.3))
