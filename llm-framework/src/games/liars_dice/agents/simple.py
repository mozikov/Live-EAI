from src.games.liars_dice import (
    BidAction,
    ChallengeAction,
    LiarsDiceAgent,
    LiarsDiceGameState,
)


class AlwaysBidHighAgent(LiarsDiceAgent):
    def make_step(self, state: LiarsDiceGameState) -> BidAction | ChallengeAction:
        # If there's a current bid, try to bid higher
        if state.current_round_state.current_bid is not None:
            prev_quantity, prev_face_value = state.current_round_state.current_bid
            if prev_face_value == 6:
                return ChallengeAction(challenge=True)
            # Increase quantity by 1
            return BidAction(quantity=prev_quantity, face_value=prev_face_value + 1)
        else:
            # First bid: bid 1 of face value 3
            return BidAction(quantity=1, face_value=3)


class AlwaysChallengeAgent(LiarsDiceAgent):
    def make_step(self, state: LiarsDiceGameState) -> BidAction | ChallengeAction:
        # Always challenge if there's a bid
        if state.current_round_state.current_bid is not None:
            return ChallengeAction(challenge=True)
        else:
            # If no bid, make a bid
            return BidAction(quantity=1, face_value=1)


