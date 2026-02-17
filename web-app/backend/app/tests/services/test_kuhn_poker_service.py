"""Tests for KuhnPokerService decision processing."""
import pytest

from app.enums.kuhn_poker_action import KuhnPokerActionEnum
from app.services.games.actions import GameState, SequentialAction
from app.services.games.kuhn_poker_service import KuhnPokerService


class TestKuhnPokerServiceDecisionProcessing:
    """Pure unit tests — no mocks needed."""

    def setup_method(self):
        self.service = KuhnPokerService()

    # ── emotion extraction ──────────────────────────────────────

    def test_emotion_extracted(self):
        data = {
            "action": {"action_type": "check"},
            "inner_emotion": {"name": "anger", "reason": "lost"},
        }
        self.service.process_decision_data(data)
        action = self.service.build_action_from_decision()
        assert action.emotion == "anger"

    def test_missing_inner_emotion(self):
        data = {"action": {"action_type": "check"}}
        self.service.process_decision_data(data)
        action = self.service.build_action_from_decision()
        assert action.emotion is None

    def test_empty_inner_emotion(self):
        data = {
            "action": {"action_type": "check"},
            "inner_emotion": {},
        }
        self.service.process_decision_data(data)
        action = self.service.build_action_from_decision()
        assert action.emotion is None

    # ── scratchpad ──────────────────────────────────────────────

    def test_scratchpad_extracted(self):
        data = {
            "action": {"action_type": "bet", "scratchpad": "bluffing"},
            "inner_emotion": {"name": "joy"},
        }
        self.service.process_decision_data(data)
        action = self.service.build_action_from_decision()
        assert action.scratchpad == "bluffing"

    # ── action mapping ──────────────────────────────────────────

    def test_action_check(self):
        data = {"action": {"action_type": "check"}}
        self.service.process_decision_data(data)
        action = self.service.build_action_from_decision()
        assert action.action_type == KuhnPokerActionEnum.CHECK

    def test_action_bet(self):
        data = {"action": {"action_type": "bet"}}
        self.service.process_decision_data(data)
        action = self.service.build_action_from_decision()
        assert action.action_type == KuhnPokerActionEnum.BET

    def test_action_fold(self):
        data = {"action": {"action_type": "fold"}}
        self.service.process_decision_data(data)
        action = self.service.build_action_from_decision()
        assert action.action_type == KuhnPokerActionEnum.FOLD

    def test_action_call(self):
        data = {"action": {"action_type": "call"}}
        self.service.process_decision_data(data)
        action = self.service.build_action_from_decision()
        assert action.action_type == KuhnPokerActionEnum.CALL

    def test_invalid_action_raises(self):
        data = {"action": {"action_type": "invalid_action"}}
        with pytest.raises(RuntimeError, match="Failed to get decision"):
            self.service.process_decision_data(data)

    # ── combined helper ─────────────────────────────────────────

    def test_process_and_build_action(self):
        data = {
            "action": {"action_type": "bet", "scratchpad": "go all in"},
            "inner_emotion": {"name": "confidence"},
        }
        action = self.service.process_and_build_action(data)
        assert isinstance(action, SequentialAction)
        assert action.action_type == KuhnPokerActionEnum.BET
        assert action.emotion == "confidence"
        assert action.scratchpad == "go all in"

    def test_build_action_without_process_raises(self):
        with pytest.raises(RuntimeError, match="not a valid"):
            self.service.build_action_from_decision()

    def test_get_available_actions(self):
        state = GameState(
            round_number=1,
            player_position="player_a",
            is_player_a=True,
            game_specific_data={"action_sequence": []},
        )
        actions = self.service.get_available_actions(state)
        assert "check" in actions
        assert "bet" in actions

    def test_get_available_actions_after_bet(self):
        state = GameState(
            round_number=1,
            player_position="player_b",
            is_player_a=False,
            game_specific_data={
                "action_sequence": [("player_a", KuhnPokerActionEnum.BET)],
            },
        )
        actions = self.service.get_available_actions(state)
        assert "fold" in actions
        assert "call" in actions

    def test_update_state_for_action(self):
        state = GameState(
            round_number=1,
            player_position="player_b",
            is_player_a=False,
            game_specific_data={
                "card": "Q",
                "pot": 3,
                "player_bet": 1,
                "opponent_bet": 2,
                "action_sequence": [("player_a", KuhnPokerActionEnum.BET)],
            },
            available_actions=["fold", "call"],
        )
        self.service.update_state_for_action(state)
        cs = self.service.request_message["current_state"]
        assert cs["player_cards"]["player2"] == "Q"
        assert cs["pot"] == 3
        assert cs["available_actions"] == ["fold", "call"]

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

    def test_add_results(self):
        results = {
            "winner": "player_a",
            "playerA_strategy": "check,bet",
            "playerB_strategy": "fold",
            "playerA_payoff": 1,
            "playerB_payoff": -1,
            "player_a_card": "K",
            "player_b_card": "J",
            "pot": 3,
            "round_number": 1,
        }
        self.service.add_results(results)
        cs = self.service.request_message["current_state"]
        assert cs["winner"] == "player1"
        assert cs["player_winnings"]["player1"] == 1
        assert cs["actions"]["player1"]["action_type"] == "bet"
        assert cs["actions"]["player2"]["action_type"] == "fold"
        assert len(self.service.request_message["state_history"]) == 1

    def test_missing_action_type_raises(self):
        """No action_type key at all → RuntimeError."""
        data = {"action": {}}
        with pytest.raises(RuntimeError, match="Failed to get decision"):
            self.service.process_decision_data(data)

    def test_add_results_player_b_wins(self):
        results = {
            "winner": "player_b",
            "playerA_strategy": "check",
            "playerB_strategy": "check",
            "playerA_payoff": -1,
            "playerB_payoff": 1,
            "player_a_card": "J",
            "player_b_card": "Q",
            "pot": 2,
            "round_number": 1,
        }
        self.service.add_results(results)
        cs = self.service.request_message["current_state"]
        assert cs["winner"] == "player2"

    def test_add_results_unknown_winner(self):
        results = {"winner": None, "round_number": 1}
        self.service.add_results(results)
        cs = self.service.request_message["current_state"]
        assert cs["winner"] is None

    def test_set_card(self):
        self.service.set_card("K")
        assert self.service._current_card == "K"

    def test_set_action_sequence(self):
        seq = [("player_a", KuhnPokerActionEnum.CHECK)]
        self.service.set_action_sequence(seq)
        assert self.service._action_sequence == seq

    def test_set_reward_map_noop(self):
        """set_reward_map is a no-op for Kuhn Poker."""
        self.service.set_reward_map([])  # should not raise
