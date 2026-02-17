"""Tests for KuhnPokerStateManager game logic."""
from unittest.mock import patch

import pytest

from app.enums.kuhn_poker_action import KuhnPokerActionEnum, KuhnPokerCardEnum
from app.services.kuhn_poker_state_manager import (
    KuhnPokerStateManager,
    _kuhn_poker_managers,
    get_kuhn_poker_manager,
    remove_kuhn_poker_manager,
)


@pytest.fixture
def manager():
    return KuhnPokerStateManager("test-session")


# ═══════════════════════════════════════════════════════════════
# Start round
# ═══════════════════════════════════════════════════════════════

class TestKuhnPokerStartRound:

    def test_start_new_round_deals_cards(self, manager):
        with patch("app.services.kuhn_poker_state_manager.random") as mock_random:
            # After shuffle, deck[0]=QUEEN, deck[1]=JACK
            def fake_shuffle(deck):
                deck[:] = [KuhnPokerCardEnum.QUEEN, KuhnPokerCardEnum.JACK, KuhnPokerCardEnum.KING]
            mock_random.shuffle.side_effect = fake_shuffle

            rnd = manager.start_new_round(1)
            assert rnd.player_a_card == KuhnPokerCardEnum.QUEEN
            assert rnd.player_b_card == KuhnPokerCardEnum.JACK
            assert rnd.player_a_card != rnd.player_b_card
            assert rnd.pot == 2

    def test_start_new_round_resets_state(self, manager):
        with patch("app.services.kuhn_poker_state_manager.random") as mock_random:
            mock_random.shuffle.side_effect = lambda d: None  # keep original order
            rnd = manager.start_new_round(1)
            assert rnd.is_terminal is False
            assert rnd.action_sequence == []


# ═══════════════════════════════════════════════════════════════
# Action processing
# ═══════════════════════════════════════════════════════════════

class TestKuhnPokerActionProcessing:

    def _deal(self, manager, card_a, card_b):
        """Helper to deal specific cards."""
        with patch("app.services.kuhn_poker_state_manager.random") as mock_random:
            def fake_shuffle(deck):
                deck[:] = [card_a, card_b, KuhnPokerCardEnum.KING]
            mock_random.shuffle.side_effect = fake_shuffle
            manager.start_new_round(1)

    def test_check_check_showdown(self, manager):
        self._deal(manager, KuhnPokerCardEnum.KING, KuhnPokerCardEnum.JACK)
        manager.process_action("player_a", KuhnPokerActionEnum.CHECK)
        manager.process_action("player_b", KuhnPokerActionEnum.CHECK)
        assert manager.current_round.is_terminal is True
        assert manager.current_round.winner == "player_a"  # King > Jack

    def test_bet_fold(self, manager):
        self._deal(manager, KuhnPokerCardEnum.JACK, KuhnPokerCardEnum.QUEEN)
        manager.process_action("player_a", KuhnPokerActionEnum.BET)
        manager.process_action("player_b", KuhnPokerActionEnum.FOLD)
        assert manager.current_round.is_terminal is True
        assert manager.current_round.winner == "player_a"

    def test_bet_call_showdown(self, manager):
        self._deal(manager, KuhnPokerCardEnum.JACK, KuhnPokerCardEnum.QUEEN)
        manager.process_action("player_a", KuhnPokerActionEnum.BET)
        manager.process_action("player_b", KuhnPokerActionEnum.CALL)
        assert manager.current_round.is_terminal is True
        assert manager.current_round.winner == "player_b"  # Queen > Jack

    def test_check_bet_call(self, manager):
        self._deal(manager, KuhnPokerCardEnum.KING, KuhnPokerCardEnum.QUEEN)
        manager.process_action("player_a", KuhnPokerActionEnum.CHECK)
        manager.process_action("player_b", KuhnPokerActionEnum.BET)
        manager.process_action("player_a", KuhnPokerActionEnum.CALL)
        assert manager.current_round.is_terminal is True
        assert manager.current_round.winner == "player_a"  # King > Queen

    def test_check_bet_fold(self, manager):
        self._deal(manager, KuhnPokerCardEnum.JACK, KuhnPokerCardEnum.QUEEN)
        manager.process_action("player_a", KuhnPokerActionEnum.CHECK)
        manager.process_action("player_b", KuhnPokerActionEnum.BET)
        manager.process_action("player_a", KuhnPokerActionEnum.FOLD)
        assert manager.current_round.is_terminal is True
        assert manager.current_round.winner == "player_b"

    def test_invalid_action_raises(self, manager):
        self._deal(manager, KuhnPokerCardEnum.JACK, KuhnPokerCardEnum.QUEEN)
        with pytest.raises(ValueError, match="not available"):
            manager.process_action("player_a", KuhnPokerActionEnum.CALL)


# ═══════════════════════════════════════════════════════════════
# Available actions
# ═══════════════════════════════════════════════════════════════

class TestKuhnPokerAvailableActions:

    def _deal_default(self, manager):
        with patch("app.services.kuhn_poker_state_manager.random") as mock_random:
            mock_random.shuffle.side_effect = lambda d: None
            manager.start_new_round(1)

    def test_first_turn_check_or_bet(self, manager):
        self._deal_default(manager)
        actions = manager.get_available_actions_for_player(is_player_a=True)
        assert KuhnPokerActionEnum.CHECK in actions
        assert KuhnPokerActionEnum.BET in actions

    def test_after_check_check_or_bet(self, manager):
        self._deal_default(manager)
        manager.process_action("player_a", KuhnPokerActionEnum.CHECK)
        actions = manager.get_available_actions_for_player(is_player_a=False)
        assert KuhnPokerActionEnum.CHECK in actions
        assert KuhnPokerActionEnum.BET in actions

    def test_after_bet_call_or_fold(self, manager):
        self._deal_default(manager)
        manager.process_action("player_a", KuhnPokerActionEnum.BET)
        actions = manager.get_available_actions_for_player(is_player_a=False)
        assert KuhnPokerActionEnum.CALL in actions
        assert KuhnPokerActionEnum.FOLD in actions

    def test_finished_round_empty(self, manager):
        self._deal_default(manager)
        manager.process_action("player_a", KuhnPokerActionEnum.BET)
        manager.process_action("player_b", KuhnPokerActionEnum.FOLD)
        actions = manager.get_available_actions_for_player(is_player_a=True)
        assert actions == []


# ═══════════════════════════════════════════════════════════════
# Whose turn
# ═══════════════════════════════════════════════════════════════

class TestKuhnPokerWhoseTurn:

    def _deal_default(self, manager):
        with patch("app.services.kuhn_poker_state_manager.random") as mock_random:
            mock_random.shuffle.side_effect = lambda d: None
            manager.start_new_round(1)

    def test_initial_player_a(self, manager):
        self._deal_default(manager)
        assert manager.whose_turn() == "player_a"

    def test_after_one_action_player_b(self, manager):
        self._deal_default(manager)
        manager.process_action("player_a", KuhnPokerActionEnum.CHECK)
        assert manager.whose_turn() == "player_b"

    def test_finished_none(self, manager):
        self._deal_default(manager)
        manager.process_action("player_a", KuhnPokerActionEnum.BET)
        manager.process_action("player_b", KuhnPokerActionEnum.FOLD)
        assert manager.whose_turn() is None


# ═══════════════════════════════════════════════════════════════
# Results
# ═══════════════════════════════════════════════════════════════

class TestKuhnPokerResults:

    def _play_round(self, manager, card_a, card_b):
        with patch("app.services.kuhn_poker_state_manager.random") as mock_random:
            def fake_shuffle(deck):
                deck[:] = [card_a, card_b, KuhnPokerCardEnum.KING]
            mock_random.shuffle.side_effect = fake_shuffle
            manager.start_new_round(1)
        manager.process_action("player_a", KuhnPokerActionEnum.CHECK)
        manager.process_action("player_b", KuhnPokerActionEnum.CHECK)

    def test_round_results_keys(self, manager):
        self._play_round(manager, KuhnPokerCardEnum.QUEEN, KuhnPokerCardEnum.JACK)
        results = manager.get_round_results()
        expected_keys = {
            "round_number", "player_a_card", "player_b_card",
            "playerA_strategy", "playerB_strategy",
            "playerA_payoff", "playerB_payoff",
            "winner", "pot", "total_score_player_a", "total_score_player_b",
            "action_sequence",
        }
        assert expected_keys.issubset(results.keys())

    def test_scores_accumulate(self, manager):
        # Round 1: player_a wins
        with patch("app.services.kuhn_poker_state_manager.random") as mock_random:
            def fake1(deck):
                deck[:] = [KuhnPokerCardEnum.KING, KuhnPokerCardEnum.JACK, KuhnPokerCardEnum.QUEEN]
            mock_random.shuffle.side_effect = fake1
            manager.start_new_round(1)
        manager.process_action("player_a", KuhnPokerActionEnum.CHECK)
        manager.process_action("player_b", KuhnPokerActionEnum.CHECK)
        manager.get_round_results()
        score_a_after_r1 = manager.total_score_player_a

        # Round 2: player_b wins
        with patch("app.services.kuhn_poker_state_manager.random") as mock_random:
            def fake2(deck):
                deck[:] = [KuhnPokerCardEnum.JACK, KuhnPokerCardEnum.KING, KuhnPokerCardEnum.QUEEN]
            mock_random.shuffle.side_effect = fake2
            manager.start_new_round(2)
        manager.process_action("player_a", KuhnPokerActionEnum.CHECK)
        manager.process_action("player_b", KuhnPokerActionEnum.CHECK)
        manager.get_round_results()

        # Scores changed from round 1
        assert manager.total_score_player_a != score_a_after_r1 or manager.total_score_player_b != 0

    def test_get_move_data(self, manager):
        with patch("app.services.kuhn_poker_state_manager.random") as mock_random:
            def fake_shuffle(deck):
                deck[:] = [KuhnPokerCardEnum.QUEEN, KuhnPokerCardEnum.JACK, KuhnPokerCardEnum.KING]
            mock_random.shuffle.side_effect = fake_shuffle
            manager.start_new_round(1)
        data = manager.get_move_data_for_player(is_player_a=True)
        assert "card" in data
        assert "pot" in data
        assert "player_bet" in data
        assert "available_actions" in data
        assert data["card"] == "Q"

    def test_winnings_after_bet_call(self, manager):
        """Exact pot/winnings after bet-call sequence."""
        with patch("app.services.kuhn_poker_state_manager.random") as mock_random:
            def fake_shuffle(deck):
                deck[:] = [KuhnPokerCardEnum.QUEEN, KuhnPokerCardEnum.JACK, KuhnPokerCardEnum.KING]
            mock_random.shuffle.side_effect = fake_shuffle
            manager.start_new_round(1)
        manager.process_action("player_a", KuhnPokerActionEnum.BET)
        manager.process_action("player_b", KuhnPokerActionEnum.CALL)
        rnd = manager.current_round
        # A=Queen, B=Jack → A bets (ante 1 + bet 1 = 2), B calls (ante 1 + call 1 = 2), pot = 4
        assert rnd.pot == 4
        assert rnd.player_a_bet == 2
        assert rnd.player_b_bet == 2
        # Queen > Jack → A wins
        assert rnd.winner == "player_a"
        assert rnd.player_a_winnings == 2  # pot(4) - own_bet(2)
        assert rnd.player_b_winnings == -2

    def test_winnings_after_fold(self, manager):
        """Winner gets opponent's ante on fold."""
        with patch("app.services.kuhn_poker_state_manager.random") as mock_random:
            def fake_shuffle(deck):
                deck[:] = [KuhnPokerCardEnum.JACK, KuhnPokerCardEnum.QUEEN, KuhnPokerCardEnum.KING]
            mock_random.shuffle.side_effect = fake_shuffle
            manager.start_new_round(1)
        manager.process_action("player_a", KuhnPokerActionEnum.BET)
        manager.process_action("player_b", KuhnPokerActionEnum.FOLD)
        rnd = manager.current_round
        assert rnd.pot == 3  # ante(1) + ante(1) + bet(1)
        assert rnd.winner == "player_a"
        assert rnd.player_a_winnings == 1  # pot(3) - own_bet(2) = 1

    def test_scores_accumulate_exact(self, manager):
        """Exact score accumulation over two rounds."""
        # R1: Q vs J, check-check → A wins 1
        with patch("app.services.kuhn_poker_state_manager.random") as mock_random:
            mock_random.shuffle.side_effect = lambda d: d.__setitem__(
                slice(None), [KuhnPokerCardEnum.QUEEN, KuhnPokerCardEnum.JACK, KuhnPokerCardEnum.KING]
            )
            manager.start_new_round(1)
        manager.process_action("player_a", KuhnPokerActionEnum.CHECK)
        manager.process_action("player_b", KuhnPokerActionEnum.CHECK)
        manager.get_round_results()
        assert manager.total_score_player_a == 1
        assert manager.total_score_player_b == -1

        # R2: J vs Q, check-check → B wins 1
        with patch("app.services.kuhn_poker_state_manager.random") as mock_random:
            mock_random.shuffle.side_effect = lambda d: d.__setitem__(
                slice(None), [KuhnPokerCardEnum.JACK, KuhnPokerCardEnum.QUEEN, KuhnPokerCardEnum.KING]
            )
            manager.start_new_round(2)
        manager.process_action("player_a", KuhnPokerActionEnum.CHECK)
        manager.process_action("player_b", KuhnPokerActionEnum.CHECK)
        manager.get_round_results()
        assert manager.total_score_player_a == 0
        assert manager.total_score_player_b == 0


# ═══════════════════════════════════════════════════════════════
# is_round_finished
# ═══════════════════════════════════════════════════════════════

class TestKuhnPokerIsRoundFinished:

    def _deal_default(self, manager):
        with patch("app.services.kuhn_poker_state_manager.random") as mock_random:
            mock_random.shuffle.side_effect = lambda d: None
            manager.start_new_round(1)

    def test_not_finished_at_start(self, manager):
        self._deal_default(manager)
        assert manager.is_round_finished() is False

    def test_finished_after_fold(self, manager):
        self._deal_default(manager)
        manager.process_action("player_a", KuhnPokerActionEnum.BET)
        manager.process_action("player_b", KuhnPokerActionEnum.FOLD)
        assert manager.is_round_finished() is True

    def test_no_round_not_finished(self, manager):
        assert manager.is_round_finished() is False


# ═══════════════════════════════════════════════════════════════
# Edge cases / defensive guards
# ═══════════════════════════════════════════════════════════════

class TestKuhnPokerEdgeCases:

    def _deal_default(self, manager):
        with patch("app.services.kuhn_poker_state_manager.random") as mock_random:
            mock_random.shuffle.side_effect = lambda d: None
            manager.start_new_round(1)

    def test_process_action_no_round_raises(self, manager):
        with pytest.raises(RuntimeError, match="No active round"):
            manager.process_action("player_a", KuhnPokerActionEnum.CHECK)

    def test_process_action_terminal_round_raises(self, manager):
        self._deal_default(manager)
        manager.process_action("player_a", KuhnPokerActionEnum.BET)
        manager.process_action("player_b", KuhnPokerActionEnum.FOLD)
        with pytest.raises(RuntimeError, match="already finished"):
            manager.process_action("player_a", KuhnPokerActionEnum.CHECK)

    def test_get_round_results_no_round_raises(self, manager):
        with pytest.raises(RuntimeError, match="No active round"):
            manager.get_round_results()

    def test_get_round_results_unfinished_raises(self, manager):
        self._deal_default(manager)
        with pytest.raises(RuntimeError, match="not finished"):
            manager.get_round_results()

    def test_get_move_data_no_round_raises(self, manager):
        with pytest.raises(RuntimeError, match="No active round"):
            manager.get_move_data_for_player(is_player_a=True)

    def test_to_dict(self, manager):
        with patch("app.services.kuhn_poker_state_manager.random") as mock_random:
            def fake_shuffle(deck):
                deck[:] = [KuhnPokerCardEnum.QUEEN, KuhnPokerCardEnum.JACK, KuhnPokerCardEnum.KING]
            mock_random.shuffle.side_effect = fake_shuffle
            manager.start_new_round(1)
        d = manager.current_round.to_dict()
        assert d["round_number"] == 1
        assert d["player_a_card"] == "Q"
        assert d["player_b_card"] == "J"
        assert d["pot"] == 2
        assert d["is_terminal"] is False

    def test_whose_turn_after_check_bet(self, manager):
        """After check-bet, it's player_a's turn (3rd action)."""
        self._deal_default(manager)
        manager.process_action("player_a", KuhnPokerActionEnum.CHECK)
        manager.process_action("player_b", KuhnPokerActionEnum.BET)
        assert manager.whose_turn() == "player_a"

    def test_whose_turn_after_bet_call_is_none(self, manager):
        """After bet-call (2 actions, terminal), whose_turn → None."""
        self._deal_default(manager)
        manager.process_action("player_a", KuhnPokerActionEnum.BET)
        manager.process_action("player_b", KuhnPokerActionEnum.CALL)
        assert manager.whose_turn() is None


# ═══════════════════════════════════════════════════════════════
# Module-level functions
# ═══════════════════════════════════════════════════════════════

class TestKuhnPokerModuleFunctions:

    def setup_method(self):
        # Clean global state
        _kuhn_poker_managers.clear()

    def teardown_method(self):
        _kuhn_poker_managers.clear()

    def test_get_manager_creates(self):
        m = get_kuhn_poker_manager("new-game")
        assert isinstance(m, KuhnPokerStateManager)
        assert m.game_ws_id == "new-game"

    def test_get_manager_returns_same(self):
        m1 = get_kuhn_poker_manager("same-game")
        m2 = get_kuhn_poker_manager("same-game")
        assert m1 is m2

    def test_remove_manager(self):
        get_kuhn_poker_manager("to-remove")
        assert "to-remove" in _kuhn_poker_managers
        remove_kuhn_poker_manager("to-remove")
        assert "to-remove" not in _kuhn_poker_managers
