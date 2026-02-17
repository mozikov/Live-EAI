"""Tests for LiarsDiceStateManager game logic."""
from unittest.mock import patch

import pytest

from app.services.liars_dice_state_manager import (
    LiarsDiceActionEnum,
    LiarsDiceStateManager,
    _liars_dice_managers,
    get_liars_dice_manager,
    remove_liars_dice_manager,
)


@pytest.fixture
def manager():
    return LiarsDiceStateManager("test-session")


def _start_with_dice(manager, dice_a, dice_b):
    """Start a round with predetermined dice."""
    all_rolls = dice_a + dice_b
    with patch("app.services.liars_dice_state_manager.random.randint", side_effect=all_rolls):
        manager.start_new_round(1)


# ═══════════════════════════════════════════════════════════════
# Start round
# ═══════════════════════════════════════════════════════════════

class TestLiarsDiceStartRound:

    def test_start_round_rolls_dice(self, manager):
        _start_with_dice(manager, [3, 4], [1, 5])
        assert manager.current_round.player_a_dice == [3, 4]
        assert manager.current_round.player_b_dice == [1, 5]

    def test_dice_count_matches(self, manager):
        _start_with_dice(manager, [2, 6], [3, 1])
        assert manager.current_round.player_a_dice_count == 2
        assert manager.current_round.player_b_dice_count == 2


# ═══════════════════════════════════════════════════════════════
# Bidding
# ═══════════════════════════════════════════════════════════════

class TestLiarsDiceBidding:

    def test_first_bid(self, manager):
        _start_with_dice(manager, [1, 2], [3, 4])
        result = manager.process_bid("player_a", 1, 3)
        assert result["action"] == "bid"
        assert manager.current_round.current_bid == (1, 3)

    def test_raise_bid_higher_quantity(self, manager):
        _start_with_dice(manager, [1, 2], [3, 4])
        manager.process_bid("player_a", 1, 3)
        manager.process_bid("player_b", 2, 3)
        assert manager.current_round.current_bid == (2, 3)

    def test_raise_bid_higher_face(self, manager):
        _start_with_dice(manager, [1, 2], [3, 4])
        manager.process_bid("player_a", 2, 3)
        manager.process_bid("player_b", 2, 5)
        assert manager.current_round.current_bid == (2, 5)

    def test_invalid_bid_lower(self, manager):
        _start_with_dice(manager, [1, 2], [3, 4])
        manager.process_bid("player_a", 2, 4)
        with pytest.raises(ValueError, match="Invalid bid"):
            manager.process_bid("player_b", 1, 3)

    def test_invalid_bid_face_value(self, manager):
        _start_with_dice(manager, [1, 2], [3, 4])
        with pytest.raises(ValueError, match="Invalid bid"):
            manager.process_bid("player_a", 1, 7)
        with pytest.raises(ValueError, match="Invalid bid"):
            manager.process_bid("player_a", 1, 0)


# ═══════════════════════════════════════════════════════════════
# Challenge
# ═══════════════════════════════════════════════════════════════

class TestLiarsDiceChallenge:

    def test_challenge_bidder_wins(self, manager):
        """actual_count >= bid → bidder wins, challenger loses die."""
        # dice: A=[3,3], B=[3,6] → bid 3x3: actual = 3+3+3+6(wild) = 4 >= 3
        _start_with_dice(manager, [3, 3], [3, 6])
        manager.process_bid("player_a", 3, 3)
        manager.process_challenge("player_b")
        assert manager.current_round.winner == "player_a"
        assert manager.current_round.loser == "player_b"
        assert manager.total_dice_player_b == 1  # lost one die

    def test_challenge_challenger_wins(self, manager):
        """actual_count < bid → challenger wins, bidder loses die."""
        # dice: A=[1,2], B=[4,5] → bid 3x3: actual = 0 < 3
        _start_with_dice(manager, [1, 2], [4, 5])
        manager.process_bid("player_a", 3, 3)
        manager.process_challenge("player_b")
        assert manager.current_round.winner == "player_b"
        assert manager.current_round.loser == "player_a"
        assert manager.total_dice_player_a == 1

    def test_wild_dice_counted(self, manager):
        """6 is wild and should be counted for any face value."""
        # dice: A=[6,6], B=[1,1] → bid 2x1: actual = 6(wild)+6(wild)+1+1 = 4 >= 2
        _start_with_dice(manager, [6, 6], [1, 1])
        manager.process_bid("player_a", 2, 1)
        manager.process_challenge("player_b")
        cr = manager.current_round.challenge_result
        assert cr["actual_count"] == 4  # two 1s + two 6s (wild)
        assert manager.current_round.winner == "player_a"

    def test_no_bid_challenge_raises(self, manager):
        _start_with_dice(manager, [1, 2], [3, 4])
        with pytest.raises(ValueError, match="Cannot challenge without a bid"):
            manager.process_challenge("player_b")


# ═══════════════════════════════════════════════════════════════
# Available actions
# ═══════════════════════════════════════════════════════════════

class TestLiarsDiceAvailableActions:

    def test_no_bid_only_bid(self, manager):
        _start_with_dice(manager, [1, 2], [3, 4])
        actions = manager.get_available_actions_for_player(is_player_a=True)
        assert actions == [LiarsDiceActionEnum.BID]

    def test_after_bid_bid_or_challenge(self, manager):
        _start_with_dice(manager, [1, 2], [3, 4])
        manager.process_bid("player_a", 1, 2)
        actions = manager.get_available_actions_for_player(is_player_a=False)
        assert LiarsDiceActionEnum.BID in actions
        assert LiarsDiceActionEnum.CHALLENGE in actions

    def test_finished_empty(self, manager):
        _start_with_dice(manager, [1, 2], [3, 4])
        manager.process_bid("player_a", 1, 2)
        manager.process_challenge("player_b")
        actions = manager.get_available_actions_for_player(is_player_a=True)
        assert actions == []


# ═══════════════════════════════════════════════════════════════
# Whose turn
# ═══════════════════════════════════════════════════════════════

class TestLiarsDiceWhoseTurn:

    def test_initial_player_a(self, manager):
        _start_with_dice(manager, [1, 2], [3, 4])
        assert manager.whose_turn() == "player_a"

    def test_after_bid_opponent(self, manager):
        _start_with_dice(manager, [1, 2], [3, 4])
        manager.process_bid("player_a", 1, 2)
        assert manager.whose_turn() == "player_b"

    def test_finished_none(self, manager):
        _start_with_dice(manager, [1, 2], [3, 4])
        manager.process_bid("player_a", 1, 2)
        manager.process_challenge("player_b")
        assert manager.whose_turn() is None


# ═══════════════════════════════════════════════════════════════
# Results
# ═══════════════════════════════════════════════════════════════

class TestLiarsDiceResults:

    def test_round_results_structure(self, manager):
        _start_with_dice(manager, [1, 2], [3, 4])
        manager.process_bid("player_a", 1, 2)
        manager.process_challenge("player_b")
        results = manager.get_round_results()
        expected_keys = {
            "round_number", "player_a_dice", "player_b_dice",
            "challenge_result", "winner", "loser",
            "total_dice_player_a", "total_dice_player_b", "is_game_over",
        }
        assert expected_keys.issubset(results.keys())

    def test_dice_count_updates(self, manager):
        _start_with_dice(manager, [1, 2], [4, 5])
        manager.process_bid("player_a", 3, 3)  # bluff — no 3s
        manager.process_challenge("player_b")
        # challenger wins → bidder (player_a) loses a die
        assert manager.total_dice_player_a == 1

    def test_game_over_zero_dice(self, manager):
        manager.total_dice_player_a = 1
        manager.total_dice_player_b = 2
        _start_with_dice(manager, [2], [4, 5])
        manager.process_bid("player_a", 3, 3)
        manager.process_challenge("player_b")
        # player_a loses → 0 dice
        assert manager.total_dice_player_a == 0
        assert manager.is_game_over() is True

    def test_get_move_data(self, manager):
        _start_with_dice(manager, [2, 5], [3, 4])
        data = manager.get_move_data_for_player(is_player_a=True)
        assert data["player_dice"] == [2, 5]
        assert data["player_dice_count"] == 2
        assert data["opponent_dice_count"] == 2
        assert "available_actions" in data
        assert "current_bid" in data


# ═══════════════════════════════════════════════════════════════
# Validation
# ═══════════════════════════════════════════════════════════════

class TestLiarsDiceValidation:

    def test_validate_bid_valid(self, manager):
        _start_with_dice(manager, [1, 2], [3, 4])
        assert manager.validate_bid(1, 3) is True

    def test_validate_bid_invalid_face(self, manager):
        _start_with_dice(manager, [1, 2], [3, 4])
        assert manager.validate_bid(1, 7) is False
        assert manager.validate_bid(1, 0) is False

    def test_validate_bid_not_higher(self, manager):
        _start_with_dice(manager, [1, 2], [3, 4])
        manager.process_bid("player_a", 2, 4)
        assert manager.validate_bid(1, 3) is False
        assert manager.validate_bid(2, 3) is False


# ═══════════════════════════════════════════════════════════════
# Module-level functions
# ═══════════════════════════════════════════════════════════════

# ═══════════════════════════════════════════════════════════════
# is_round_finished / is_game_over
# ═══════════════════════════════════════════════════════════════

class TestLiarsDiceRoundFinished:

    def test_not_finished_at_start(self, manager):
        _start_with_dice(manager, [1, 2], [3, 4])
        assert manager.is_round_finished() is False

    def test_finished_after_challenge(self, manager):
        _start_with_dice(manager, [1, 2], [3, 4])
        manager.process_bid("player_a", 1, 2)
        manager.process_challenge("player_b")
        assert manager.is_round_finished() is True

    def test_no_round_not_finished(self, manager):
        assert manager.is_round_finished() is False

    def test_game_not_over_initially(self, manager):
        assert manager.is_game_over() is False


# ═══════════════════════════════════════════════════════════════
# get_game_state_for_llm
# ═══════════════════════════════════════════════════════════════

class TestLiarsDiceGameStateForLlm:

    def test_state_for_llm_player_a(self, manager):
        _start_with_dice(manager, [2, 5], [3, 4])
        state = manager.get_game_state_for_llm(is_player_a=True)
        assert state["round_num"] == 1
        assert state["player_dice"]["player1"] == [2, 5]
        assert state["player_dice"]["player2"] == []  # hidden
        assert state["player_dice_count"]["player1"] == 2

    def test_state_for_llm_player_b(self, manager):
        _start_with_dice(manager, [2, 5], [3, 4])
        state = manager.get_game_state_for_llm(is_player_a=False)
        assert state["player_dice"]["player2"] == [3, 4]
        assert state["player_dice"]["player1"] == []

    def test_state_for_llm_no_round_raises(self, manager):
        with pytest.raises(RuntimeError, match="No active round"):
            manager.get_game_state_for_llm(is_player_a=True)


# ═══════════════════════════════════════════════════════════════
# Module-level functions
# ═══════════════════════════════════════════════════════════════

class TestLiarsDiceModuleFunctions:

    def setup_method(self):
        _liars_dice_managers.clear()

    def teardown_method(self):
        _liars_dice_managers.clear()

    def test_get_manager_creates(self):
        m = get_liars_dice_manager("new-game")
        assert isinstance(m, LiarsDiceStateManager)

    def test_get_manager_returns_same(self):
        m1 = get_liars_dice_manager("same-game")
        m2 = get_liars_dice_manager("same-game")
        assert m1 is m2

    def test_remove_manager(self):
        get_liars_dice_manager("to-remove")
        assert "to-remove" in _liars_dice_managers
        remove_liars_dice_manager("to-remove")
        assert "to-remove" not in _liars_dice_managers
