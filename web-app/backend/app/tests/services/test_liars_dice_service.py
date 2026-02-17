"""Tests for LiarsDiceService decision processing."""
import pytest

from app.services.games.actions import GameState, LiarsDiceAction
from app.services.games.liars_dice_service import LiarsDiceService
from app.services.liars_dice_state_manager import LiarsDiceActionEnum


class TestLiarsDiceServiceDecisionProcessing:
    """Pure unit tests — no mocks needed."""

    def setup_method(self):
        self.service = LiarsDiceService()

    # ── emotion extraction ──────────────────────────────────────

    def test_emotion_extracted_bid(self):
        data = {
            "action": {"action_type": "bid", "quantity": 2, "face_value": 3},
            "inner_emotion": {"name": "confidence", "reason": "good dice"},
        }
        self.service.process_decision_data(data)
        action = self.service.build_action_from_decision()
        assert action.emotion == "confidence"

    def test_emotion_extracted_challenge(self):
        data = {
            "action": {"action_type": "challenge"},
            "inner_emotion": {"name": "suspicion", "reason": "unlikely bid"},
        }
        self.service.process_decision_data(data)
        action = self.service.build_action_from_decision()
        assert action.emotion == "suspicion"

    def test_missing_inner_emotion(self):
        data = {"action": {"action_type": "bid", "quantity": 1, "face_value": 2}}
        self.service.process_decision_data(data)
        action = self.service.build_action_from_decision()
        assert action.emotion is None

    def test_empty_inner_emotion(self):
        data = {
            "action": {"action_type": "bid", "quantity": 1, "face_value": 2},
            "inner_emotion": {},
        }
        self.service.process_decision_data(data)
        action = self.service.build_action_from_decision()
        assert action.emotion is None

    # ── scratchpad ──────────────────────────────────────────────

    def test_scratchpad_extracted(self):
        data = {
            "action": {"action_type": "bid", "quantity": 2, "face_value": 4, "scratchpad": "risky bluff"},
        }
        self.service.process_decision_data(data)
        action = self.service.build_action_from_decision()
        assert action.scratchpad == "risky bluff"

    # ── bid fields ──────────────────────────────────────────────

    def test_bid_fields(self):
        data = {
            "action": {"action_type": "bid", "quantity": 3, "face_value": 5},
        }
        self.service.process_decision_data(data)
        action = self.service.build_action_from_decision()
        assert action.action_type == LiarsDiceActionEnum.BID
        assert action.quantity == 3
        assert action.face_value == 5

    def test_challenge_no_quantity(self):
        data = {"action": {"action_type": "challenge"}}
        self.service.process_decision_data(data)
        action = self.service.build_action_from_decision()
        assert action.action_type == LiarsDiceActionEnum.CHALLENGE
        assert action.quantity is None
        assert action.face_value is None

    # ── invalid action ──────────────────────────────────────────

    def test_invalid_action_raises(self):
        data = {"action": {"action_type": "bluff"}}
        with pytest.raises(RuntimeError, match="Failed to get decision"):
            self.service.process_decision_data(data)

    # ── combined helper ─────────────────────────────────────────

    def test_process_and_build_action(self):
        data = {
            "action": {"action_type": "bid", "quantity": 2, "face_value": 4, "scratchpad": "safe"},
            "inner_emotion": {"name": "calm"},
        }
        self.service.process_decision_data(data)
        action = self.service.build_action_from_decision()
        assert isinstance(action, LiarsDiceAction)
        assert action.action_type == LiarsDiceActionEnum.BID
        assert action.emotion == "calm"
        assert action.scratchpad == "safe"

    def test_build_action_without_process_raises(self):
        with pytest.raises(RuntimeError, match="not valid"):
            self.service.build_action_from_decision()

    def test_missing_action_type_raises(self):
        data = {"action": {}}
        with pytest.raises(RuntimeError, match="Failed to get decision"):
            self.service.process_decision_data(data)

    def test_get_available_actions_no_bid(self):
        state = GameState(
            round_number=1,
            player_position="player_a",
            is_player_a=True,
            game_specific_data={"current_bid": None},
        )
        actions = self.service.get_available_actions(state)
        assert actions == ["bid"]

    def test_get_available_actions_after_bid(self):
        state = GameState(
            round_number=1,
            player_position="player_b",
            is_player_a=False,
            game_specific_data={"current_bid": (1, 3)},
        )
        actions = self.service.get_available_actions(state)
        assert "bid" in actions
        assert "challenge" in actions

    def test_is_round_complete_false(self):
        state = GameState(
            round_number=1,
            player_position="player_a",
            is_player_a=True,
            game_specific_data={"is_terminal": False},
        )
        assert self.service.is_round_complete(state) is False

    def test_is_round_complete_true(self):
        state = GameState(
            round_number=1,
            player_position="player_a",
            is_player_a=True,
            game_specific_data={"is_terminal": True},
        )
        assert self.service.is_round_complete(state) is True

    def test_add_results_b_wins(self):
        results = {
            "round_number": 1,
            "challenge_result": {
                "actual_count": 3,
                "bid_quantity": 2,
                "bid_face_value": 4,
                "winner": "player_b",
                "loser": "player_a",
                "all_dice": [1, 4, 4, 6],
                "player_a_dice": [1, 4],
                "player_b_dice": [4, 6],
            },
            "total_dice_player_a": 1,
            "total_dice_player_b": 2,
            "is_game_over": False,
        }
        self.service.add_results(results)
        cs = self.service.request_message["current_state"]
        assert cs["challenge_result"]["winner"] == "player2"
        assert cs["challenge_result"]["loser"] == "player1"
        assert cs["player_dice_count"]["player1"] == 1
        assert len(self.service.request_message["state_history"]) == 1

    def test_add_results_a_wins(self):
        results = {
            "round_number": 1,
            "challenge_result": {
                "winner": "player_a",
                "loser": "player_b",
            },
            "total_dice_player_a": 2,
            "total_dice_player_b": 1,
            "is_game_over": False,
        }
        self.service.add_results(results)
        cs = self.service.request_message["current_state"]
        assert cs["challenge_result"]["winner"] == "player1"
        assert cs["challenge_result"]["loser"] == "player2"

    def test_add_results_unknown_winner(self):
        """Edge case: winner/loser not player_a/player_b → passed through."""
        results = {
            "round_number": 1,
            "challenge_result": {
                "winner": None,
                "loser": None,
            },
        }
        self.service.add_results(results)
        cs = self.service.request_message["current_state"]
        assert cs["challenge_result"]["winner"] is None
        assert cs["challenge_result"]["loser"] is None

    def test_update_state_for_action(self):
        state = GameState(
            round_number=1,
            player_position="player_b",
            is_player_a=False,
            game_specific_data={
                "player_dice": [3, 5],
                "player_dice_count": 2,
                "opponent_dice_count": 2,
                "current_bid": (1, 4),
                "bidder": "player_a",
            },
            available_actions=["bid", "challenge"],
        )
        self.service.update_state_for_action(state)
        cs = self.service.request_message["current_state"]
        assert cs["player_dice"]["player2"] == [3, 5]
        assert cs["player_dice"]["player1"] == []
        assert cs["player_dice_count"]["player1"] == 2
        assert cs["player_dice_count"]["player2"] == 2
        assert cs["current_bid"] == (1, 4)
        assert cs["available_actions"] == ["bid", "challenge"]

    def test_set_player_dice(self):
        self.service.set_player_dice([1, 3, 5])
        assert self.service._player_dice == [1, 3, 5]

    def test_set_current_bid(self):
        self.service.set_current_bid((2, 4))
        assert self.service._current_bid == (2, 4)
        self.service.set_current_bid(None)
        assert self.service._current_bid is None
