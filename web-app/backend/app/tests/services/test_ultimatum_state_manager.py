"""Tests for UltimatumStateManager game logic."""
import pytest

from app.enums.ultimatum_action import UltimatumPhase, UltimatumResponseEnum
from app.services.ultimatum_state_manager import (
    UltimatumStateManager,
    _ultimatum_managers,
    get_ultimatum_manager,
    remove_ultimatum_manager,
)


@pytest.fixture
def manager():
    return UltimatumStateManager("test-session")


# ═══════════════════════════════════════════════════════════════
# Start round
# ═══════════════════════════════════════════════════════════════

class TestUltimatumStartRound:

    def test_start_new_round(self, manager):
        rnd = manager.start_new_round(1)
        assert rnd.phase == UltimatumPhase.PROPOSAL
        assert rnd.total_sum == 10

    def test_custom_total_sum(self):
        m = UltimatumStateManager("custom", total_sum=20)
        rnd = m.start_new_round(1)
        assert rnd.total_sum == 20


# ═══════════════════════════════════════════════════════════════
# Proposal
# ═══════════════════════════════════════════════════════════════

class TestUltimatumProposal:

    def test_process_proposal(self, manager):
        manager.start_new_round(1)
        result = manager.process_proposal(7)
        assert result["proposer_keeps"] == 7
        assert result["responder_gets"] == 3
        assert manager.current_round.phase == UltimatumPhase.RESPONSE

    def test_proposal_zero(self, manager):
        manager.start_new_round(1)
        result = manager.process_proposal(0)
        assert result["proposer_keeps"] == 0
        assert result["responder_gets"] == 10

    def test_proposal_all(self, manager):
        manager.start_new_round(1)
        result = manager.process_proposal(10)
        assert result["proposer_keeps"] == 10
        assert result["responder_gets"] == 0

    def test_invalid_proposal_negative(self, manager):
        manager.start_new_round(1)
        with pytest.raises(ValueError, match="Invalid proposal"):
            manager.process_proposal(-1)

    def test_invalid_proposal_exceeds_total(self, manager):
        manager.start_new_round(1)
        with pytest.raises(ValueError, match="Invalid proposal"):
            manager.process_proposal(11)

    def test_proposal_wrong_phase(self, manager):
        manager.start_new_round(1)
        manager.process_proposal(5)  # moves to RESPONSE phase
        with pytest.raises(ValueError, match="Invalid phase"):
            manager.process_proposal(3)


# ═══════════════════════════════════════════════════════════════
# Response
# ═══════════════════════════════════════════════════════════════

class TestUltimatumResponse:

    def _propose(self, manager, keep=5):
        manager.start_new_round(1)
        manager.process_proposal(keep)

    def test_accept(self, manager):
        self._propose(manager, keep=7)
        result = manager.process_response(UltimatumResponseEnum.ACCEPT)
        assert result["proposer_payoff"] == 7
        assert result["responder_payoff"] == 3
        assert result["is_terminal"] is True
        assert manager.current_round.phase == UltimatumPhase.FINISHED

    def test_reject(self, manager):
        self._propose(manager, keep=7)
        result = manager.process_response(UltimatumResponseEnum.REJECT)
        assert result["proposer_payoff"] == 0
        assert result["responder_payoff"] == 0
        assert result["is_terminal"] is True

    def test_response_wrong_phase(self, manager):
        manager.start_new_round(1)
        with pytest.raises(ValueError, match="Invalid phase"):
            manager.process_response(UltimatumResponseEnum.ACCEPT)


# ═══════════════════════════════════════════════════════════════
# Phase checks
# ═══════════════════════════════════════════════════════════════

class TestUltimatumPhaseChecks:

    def test_is_proposer_turn(self, manager):
        manager.start_new_round(1)
        assert manager.is_proposer_turn() is True
        assert manager.is_responder_turn() is False

    def test_is_responder_turn(self, manager):
        manager.start_new_round(1)
        manager.process_proposal(5)
        assert manager.is_proposer_turn() is False
        assert manager.is_responder_turn() is True

    def test_get_current_phase(self, manager):
        assert manager.get_current_phase() is None
        manager.start_new_round(1)
        assert manager.get_current_phase() == UltimatumPhase.PROPOSAL
        manager.process_proposal(5)
        assert manager.get_current_phase() == UltimatumPhase.RESPONSE
        manager.process_response(UltimatumResponseEnum.ACCEPT)
        assert manager.get_current_phase() == UltimatumPhase.FINISHED


# ═══════════════════════════════════════════════════════════════
# Results
# ═══════════════════════════════════════════════════════════════

class TestUltimatumResults:

    def _play_round(self, manager, keep=5, accept=True):
        manager.start_new_round(len(manager.round_history) + 1)
        manager.process_proposal(keep)
        resp = UltimatumResponseEnum.ACCEPT if accept else UltimatumResponseEnum.REJECT
        manager.process_response(resp)

    def test_end_round(self, manager):
        self._play_round(manager)
        result = manager.end_round()
        assert "round_state" in result
        assert manager.current_round is None
        assert len(manager.round_history) == 1

    def test_scores_accumulate(self, manager):
        self._play_round(manager, keep=7, accept=True)
        manager.end_round()
        assert manager.total_score_proposer == 7
        assert manager.total_score_responder == 3

        self._play_round(manager, keep=6, accept=True)
        manager.end_round()
        assert manager.total_score_proposer == 13
        assert manager.total_score_responder == 7

    def test_get_state_for_player_proposer(self, manager):
        manager.start_new_round(1)
        state = manager.get_state_for_player(is_proposer=True)
        assert state["your_role"] == "proposer"
        assert state["is_your_turn"] is True

    def test_get_state_for_player_responder(self, manager):
        manager.start_new_round(1)
        manager.process_proposal(5)
        state = manager.get_state_for_player(is_proposer=False)
        assert state["your_role"] == "responder"
        assert state["is_your_turn"] is True

    def test_get_state_for_llm(self, manager):
        manager.start_new_round(1)
        manager.process_proposal(6)
        state = manager.get_state_for_llm(is_proposer=False)
        assert state["round_num"] == 1
        assert state["total_sum"] == 10
        assert state["proposer_takes"] == 6
        assert state["responder_takes"] == 4

    def test_get_history_for_llm(self, manager):
        self._play_round(manager, keep=7, accept=True)
        manager.end_round()
        self._play_round(manager, keep=4, accept=False)
        manager.end_round()

        history = manager.get_history_for_llm()
        assert len(history) == 2
        assert history[0]["proposer_takes"] == 7
        assert history[0]["responder_agreed"] is True
        assert history[1]["proposer_takes"] == 4
        assert history[1]["responder_agreed"] is False


# ═══════════════════════════════════════════════════════════════
# Module-level functions
# ═══════════════════════════════════════════════════════════════

# ═══════════════════════════════════════════════════════════════
# Edge cases / no active round
# ═══════════════════════════════════════════════════════════════

class TestUltimatumEdgeCases:

    def test_get_state_for_player_no_round(self, manager):
        state = manager.get_state_for_player(is_proposer=True)
        assert state["phase"] is None
        assert state["is_your_turn"] is False

    def test_get_state_for_llm_no_round(self, manager):
        state = manager.get_state_for_llm(is_proposer=True)
        assert state == {}

    def test_end_round_no_active_round_raises(self, manager):
        with pytest.raises(ValueError, match="No active round"):
            manager.end_round()

    def test_process_proposal_no_round_raises(self, manager):
        with pytest.raises(ValueError, match="No active round"):
            manager.process_proposal(5)

    def test_process_response_no_round_raises(self, manager):
        with pytest.raises(ValueError, match="No active round"):
            manager.process_response(UltimatumResponseEnum.ACCEPT)

    def test_get_history_for_llm_empty(self, manager):
        assert manager.get_history_for_llm() == []

    def test_is_proposer_turn_no_round(self, manager):
        assert manager.is_proposer_turn() is False

    def test_is_responder_turn_no_round(self, manager):
        assert manager.is_responder_turn() is False

    def test_get_state_for_player_terminal(self, manager):
        """Terminal state includes response and payoffs."""
        manager.start_new_round(1)
        manager.process_proposal(8)
        manager.process_response(UltimatumResponseEnum.ACCEPT)
        state = manager.get_state_for_player(is_proposer=True)
        assert state["is_terminal"] is True
        assert state["response"] == "accept"
        assert state["proposer_payoff"] == 8
        assert state["responder_payoff"] == 2


# ═══════════════════════════════════════════════════════════════
# Module-level functions
# ═══════════════════════════════════════════════════════════════

class TestUltimatumModuleFunctions:

    def setup_method(self):
        _ultimatum_managers.clear()

    def teardown_method(self):
        _ultimatum_managers.clear()

    def test_get_manager_creates(self):
        m = get_ultimatum_manager("new-game")
        assert isinstance(m, UltimatumStateManager)

    def test_get_manager_returns_same(self):
        m1 = get_ultimatum_manager("same-game")
        m2 = get_ultimatum_manager("same-game")
        assert m1 is m2

    def test_remove_manager(self):
        get_ultimatum_manager("to-remove")
        assert "to-remove" in _ultimatum_managers
        remove_ultimatum_manager("to-remove")
        assert "to-remove" not in _ultimatum_managers
