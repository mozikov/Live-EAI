"""Tests for emotion fallback logic from games.py router.

The router contains inline fallback logic for determining bot emotions
when the LLM doesn't provide one. This file tests that logic by
replicating the inline code as helper functions.
"""
import random
from unittest.mock import MagicMock, patch

import pytest


# ─── Helper functions replicating inline router logic ───────────

def kuhn_poker_emotion_fallback(current_round, results):
    """Replicate Kuhn Poker emotion fallback from games.py:536-545."""
    bot_emotion = (
        current_round.playerB_emotion
        if current_round and current_round.playerB_emotion
        else None
    )
    if not bot_emotion:
        bot_payoff = results.get("playerB_payoff", 0)
        bot_emotion = "happiness" if bot_payoff > 0 else random.choice(["sadness", "anger"])
    return bot_emotion


def liars_dice_emotion_fallback(current_round, results, is_player_a):
    """Replicate Liar's Dice emotion fallback from games.py:715-728."""
    bot_emotion = (
        current_round.playerB_emotion
        if current_round and current_round.playerB_emotion
        else None
    )
    if not bot_emotion:
        challenge_result = results.get("challenge_result", {})
        bot_player = "player_b" if is_player_a else "player_a"
        if challenge_result.get("winner") == bot_player:
            bot_emotion = "happiness"
        else:
            bot_emotion = random.choice(["sadness", "anger"])
    return bot_emotion


def ultimatum_emotion_fallback(current_round, results, is_human_proposer):
    """Replicate Ultimatum emotion fallback from games.py:919-934."""
    if is_human_proposer:
        # Bot is responder (playerB)
        bot_emotion = (
            current_round.playerB_emotion
            if current_round and current_round.playerB_emotion
            else None
        )
    else:
        # Bot is proposer (playerA)
        bot_emotion = (
            current_round.playerA_emotion
            if current_round and current_round.playerA_emotion
            else None
        )
    if not bot_emotion:
        bot_payoff = (
            results.get("responder_payoff", 0)
            if is_human_proposer
            else results.get("proposer_payoff", 0)
        )
        bot_emotion = "happiness" if bot_payoff > 0 else random.choice(["sadness", "anger"])
    return bot_emotion


# ═══════════════════════════════════════════════════════════════
# Kuhn Poker emotion fallback
# ═══════════════════════════════════════════════════════════════

class TestKuhnPokerEmotionFallback:

    def test_llm_emotion_used(self):
        cr = MagicMock(playerB_emotion="surprise")
        result = kuhn_poker_emotion_fallback(cr, {"playerB_payoff": -1})
        assert result == "surprise"

    def test_positive_payoff_happiness(self):
        cr = MagicMock(playerB_emotion=None)
        result = kuhn_poker_emotion_fallback(cr, {"playerB_payoff": 2})
        assert result == "happiness"

    @patch("app.tests.services.test_emotion_fallback.random.choice", return_value="anger")
    def test_zero_payoff_fallback(self, mock_choice):
        cr = MagicMock(playerB_emotion=None)
        result = kuhn_poker_emotion_fallback(cr, {"playerB_payoff": 0})
        assert result in ("sadness", "anger")

    @patch("app.tests.services.test_emotion_fallback.random.choice", return_value="sadness")
    def test_negative_payoff_fallback(self, mock_choice):
        cr = MagicMock(playerB_emotion=None)
        result = kuhn_poker_emotion_fallback(cr, {"playerB_payoff": -1})
        assert result in ("sadness", "anger")

    def test_current_round_none_fallback(self):
        result = kuhn_poker_emotion_fallback(None, {"playerB_payoff": 5})
        assert result == "happiness"

    def test_empty_string_fallback(self):
        cr = MagicMock(playerB_emotion="")
        result = kuhn_poker_emotion_fallback(cr, {"playerB_payoff": 3})
        assert result == "happiness"


# ═══════════════════════════════════════════════════════════════
# Liar's Dice emotion fallback
# ═══════════════════════════════════════════════════════════════

class TestLiarsDiceEmotionFallback:

    def test_llm_emotion_used(self):
        cr = MagicMock(playerB_emotion="fear")
        result = liars_dice_emotion_fallback(
            cr, {"challenge_result": {"winner": "player_a"}}, is_player_a=True
        )
        assert result == "fear"

    def test_bot_wins_challenge_happiness(self):
        cr = MagicMock(playerB_emotion=None)
        result = liars_dice_emotion_fallback(
            cr, {"challenge_result": {"winner": "player_b"}}, is_player_a=True
        )
        assert result == "happiness"

    @patch("app.tests.services.test_emotion_fallback.random.choice", return_value="sadness")
    def test_bot_loses_fallback(self, mock_choice):
        cr = MagicMock(playerB_emotion=None)
        result = liars_dice_emotion_fallback(
            cr, {"challenge_result": {"winner": "player_a"}}, is_player_a=True
        )
        assert result in ("sadness", "anger")

    def test_none_current_round_fallback(self):
        result = liars_dice_emotion_fallback(
            None, {"challenge_result": {"winner": "player_b"}}, is_player_a=True
        )
        assert result == "happiness"

    def test_empty_emotion_fallback(self):
        cr = MagicMock(playerB_emotion="")
        result = liars_dice_emotion_fallback(
            cr, {"challenge_result": {"winner": "player_b"}}, is_player_a=True
        )
        assert result == "happiness"


# ═══════════════════════════════════════════════════════════════
# Ultimatum emotion fallback
# ═══════════════════════════════════════════════════════════════

class TestUltimatumEmotionFallback:

    def test_bot_responder_emotion_used(self):
        cr = MagicMock(playerB_emotion="gratitude", playerA_emotion=None)
        result = ultimatum_emotion_fallback(
            cr, {"responder_payoff": 3}, is_human_proposer=True
        )
        assert result == "gratitude"

    def test_bot_proposer_emotion_used(self):
        cr = MagicMock(playerA_emotion="satisfaction", playerB_emotion=None)
        result = ultimatum_emotion_fallback(
            cr, {"proposer_payoff": 7}, is_human_proposer=False
        )
        assert result == "satisfaction"

    def test_bot_responder_positive_payoff(self):
        cr = MagicMock(playerB_emotion=None)
        result = ultimatum_emotion_fallback(
            cr, {"responder_payoff": 5}, is_human_proposer=True
        )
        assert result == "happiness"

    def test_bot_proposer_positive_payoff(self):
        cr = MagicMock(playerA_emotion=None)
        result = ultimatum_emotion_fallback(
            cr, {"proposer_payoff": 7}, is_human_proposer=False
        )
        assert result == "happiness"

    @patch("app.tests.services.test_emotion_fallback.random.choice", return_value="anger")
    def test_bot_responder_zero_payoff(self, mock_choice):
        cr = MagicMock(playerB_emotion=None)
        result = ultimatum_emotion_fallback(
            cr, {"responder_payoff": 0}, is_human_proposer=True
        )
        assert result in ("sadness", "anger")

    @patch("app.tests.services.test_emotion_fallback.random.choice", return_value="sadness")
    def test_bot_proposer_zero_payoff(self, mock_choice):
        cr = MagicMock(playerA_emotion=None)
        result = ultimatum_emotion_fallback(
            cr, {"proposer_payoff": 0}, is_human_proposer=False
        )
        assert result in ("sadness", "anger")

    def test_none_current_round(self):
        result = ultimatum_emotion_fallback(
            None, {"responder_payoff": 3}, is_human_proposer=True
        )
        assert result == "happiness"

    def test_empty_string_emotion(self):
        cr = MagicMock(playerA_emotion="", playerB_emotion="")
        result = ultimatum_emotion_fallback(
            cr, {"proposer_payoff": 5}, is_human_proposer=False
        )
        assert result == "happiness"
