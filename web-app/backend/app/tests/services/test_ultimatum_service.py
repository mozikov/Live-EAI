"""Tests for UltimatumService decision processing."""
import pytest

from app.enums.ultimatum_action import UltimatumResponseEnum
from app.services.games.actions import UltimatumProposalAction, UltimatumResponseAction
from app.services.games.ultimatum_service import UltimatumService


class TestUltimatumServiceDecisionProcessing:
    """Pure unit tests — no mocks needed."""

    def setup_method(self):
        self.service = UltimatumService()

    # ── emotion extraction ──────────────────────────────────────

    def test_proposer_emotion_extracted(self):
        self.service._is_proposer = True
        data = {
            "action": {"amount_to_keep": 7, "amount_to_give": 3},
            "inner_emotion": {"name": "greed", "reason": "want more"},
        }
        self.service.process_decision_data(data)
        action = self.service.build_action_from_decision()
        assert isinstance(action, UltimatumProposalAction)
        assert action.emotion == "greed"

    def test_responder_emotion_extracted(self):
        self.service._is_proposer = False
        data = {
            "action": {"agree": True},
            "inner_emotion": {"name": "satisfaction", "reason": "fair offer"},
        }
        self.service.process_decision_data(data)
        action = self.service.build_action_from_decision()
        assert isinstance(action, UltimatumResponseAction)
        assert action.emotion == "satisfaction"

    def test_missing_inner_emotion(self):
        self.service._is_proposer = True
        data = {"action": {"amount_to_keep": 5}}
        self.service.process_decision_data(data)
        action = self.service.build_action_from_decision()
        assert action.emotion is None

    def test_empty_inner_emotion(self):
        self.service._is_proposer = False
        data = {
            "action": {"agree": True},
            "inner_emotion": {},
        }
        self.service.process_decision_data(data)
        action = self.service.build_action_from_decision()
        assert action.emotion is None

    # ── scratchpad ──────────────────────────────────────────────

    def test_scratchpad_proposer(self):
        self.service._is_proposer = True
        data = {
            "action": {"amount_to_keep": 6, "scratchpad": "fair split"},
        }
        self.service.process_decision_data(data)
        action = self.service.build_action_from_decision()
        assert action.scratchpad == "fair split"

    def test_scratchpad_responder(self):
        self.service._is_proposer = False
        data = {
            "action": {"agree": False, "scratchpad": "too greedy"},
        }
        self.service.process_decision_data(data)
        action = self.service.build_action_from_decision()
        assert action.scratchpad == "too greedy"

    # ── proposer amounts ────────────────────────────────────────

    def test_proposer_amounts(self):
        self.service._is_proposer = True
        data = {"action": {"amount_to_keep": 7, "amount_to_give": 3}}
        self.service.process_decision_data(data)
        action = self.service.build_action_from_decision()
        assert isinstance(action, UltimatumProposalAction)
        assert action.amount_to_keep == 7
        assert action.amount_to_give == 3

    def test_proposer_amount_to_give_calculated(self):
        """When amount_to_give is missing, it's calculated as total_sum - keep."""
        self.service._is_proposer = True
        self.service._total_sum = 10
        data = {"action": {"amount_to_keep": 4}}
        self.service.process_decision_data(data)
        action = self.service.build_action_from_decision()
        assert action.amount_to_give == 6

    # ── responder actions ───────────────────────────────────────

    def test_responder_accept(self):
        self.service._is_proposer = False
        data = {"action": {"agree": True}}
        self.service.process_decision_data(data)
        action = self.service.build_action_from_decision()
        assert isinstance(action, UltimatumResponseAction)
        assert action.response == UltimatumResponseEnum.ACCEPT

    def test_responder_reject(self):
        self.service._is_proposer = False
        data = {"action": {"agree": False}}
        self.service.process_decision_data(data)
        action = self.service.build_action_from_decision()
        assert action.response == UltimatumResponseEnum.REJECT

    # ── update_state_for_request ────────────────────────────────

    def test_update_state_for_request(self):
        self.service.update_state_for_request(
            current_state={"round_num": 1},
            state_history=[],
            is_proposer=True,
        )
        msg = self.service.request_message
        assert msg["agent_role"] == "proposer"
        assert msg["agent_name"] == "player1"

        self.service.update_state_for_request(
            current_state={"round_num": 2},
            state_history=[],
            is_proposer=False,
        )
        msg = self.service.request_message
        assert msg["agent_role"] == "responder"
        assert msg["agent_name"] == "player2"

    # ── set_game_config ─────────────────────────────────────────

    def test_set_game_config(self):
        self.service.set_game_config(total_sum=20)
        assert self.service._total_sum == 20
        assert self.service.request_message["game_config"]["total_sum"] == 20

    # ── combined helper ─────────────────────────────────────────

    def test_process_and_build_action(self):
        self.service._is_proposer = True
        data = {
            "action": {"amount_to_keep": 5, "amount_to_give": 5, "scratchpad": "50/50"},
            "inner_emotion": {"name": "fairness"},
        }
        action = self.service.process_and_build_action(data)
        assert isinstance(action, UltimatumProposalAction)
        assert action.amount_to_keep == 5
        assert action.amount_to_give == 5
        assert action.emotion == "fairness"

    def test_build_action_without_decision_raises(self):
        with pytest.raises(ValueError, match="No decision"):
            self.service.build_action_from_decision()

    def test_responder_default_agree_false(self):
        """When agree key is missing, defaults to False → REJECT."""
        self.service._is_proposer = False
        data = {"action": {}}
        self.service.process_decision_data(data)
        action = self.service.build_action_from_decision()
        assert action.response == UltimatumResponseEnum.REJECT

    def test_request_message_structure(self):
        msg = self.service.request_message
        assert msg["game_name"] == "ultimatum"
        assert "game_config" in msg
        assert "agent_config" in msg
        assert msg["agent_config"]["emotion_name"] == "none"
