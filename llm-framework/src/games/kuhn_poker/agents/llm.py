from src.games.kuhn_poker import (
    KuhnPokerAction,
    KuhnPokerAgent,
    KuhnPokerGameState,
)
from src.llm.prompts import GamePromptComponent, PromptComponent
from src.llm_agent import LLMAgent


class KuhnPokerLLMAgent(LLMAgent, KuhnPokerAgent):
    game_name: str = "kuhn_poker"

    check_emotion_after_round: bool = True
    check_emotion_after_player_turn: bool = False

    @property
    def action_class(self) -> type[KuhnPokerAction]:
        return KuhnPokerAction

    def _find_player_in_dict(self, player_dict: dict, player_name: str):
        """Find player by name in a dict keyed by Player objects.

        This is needed because Player object instances may differ between
        the agent's self.player and the players in round state dictionaries.
        """
        for player in player_dict.keys():
            if player.name == player_name:
                return player
        return None

    def _get_value_for_player(self, player_dict: dict, player_name: str, default=None):
        """Get value from a dict keyed by Player objects, matching by name."""
        player = self._find_player_in_dict(player_dict, player_name)
        if player is not None:
            return player_dict.get(player, default)
        return default

    def __get_game_setup_prompt_components(
        self, state: KuhnPokerGameState
    ) -> list[PromptComponent]:
        round_state = state.current_round_state
        my_name = self.player.name

        setup: list[PromptComponent] = [
            GamePromptComponent(
                game_name=self.game_name,
                component_name="intro",
                params={"opponent": self.configs.keywords.get("opponent", "opponent")},
            ),
            GamePromptComponent(
                game_name=self.game_name,
                component_name="rules",
                params={
                    "ante": str(state.game_config.ante),
                    "bet_amount": str(state.game_config.bet_amount),
                    "currency": self.configs.keywords.get("currency", "chips"),
                    "pot_after_check": str(state.game_config.ante * 2),
                    "pot_after_call": str(state.game_config.ante * 2 + state.game_config.bet_amount * 2),
                },
            ),
        ]

        # Add current card information
        my_card = self._get_value_for_player(round_state.player_cards, my_name)
        if my_card:
            card_component = GamePromptComponent(
                game_name=self.game_name,
                component_name="card_dealt",
                params={"card": my_card.value},
            )
            setup.append(card_component)

        # Add history of previous rounds
        for round_idx, past_round_state in enumerate(state.history):
            # Get actions
            player_actions_list = []
            opponent_actions_list = []

            for player, action in past_round_state.actions.items():
                action_str = action.action_type.value.upper()
                if player.name == my_name:
                    player_actions_list.append(action_str)
                else:
                    opponent_actions_list.append(action_str)

            player_actions_str = ", ".join(player_actions_list) if player_actions_list else "None"
            opponent_actions_str = ", ".join(opponent_actions_list) if opponent_actions_list else "None"

            # Determine winner
            winner_str = "You" if past_round_state.winner and past_round_state.winner.name == my_name else "Opponent"

            # Get winnings
            player_winnings = self._get_value_for_player(past_round_state.player_winnings, my_name, 0)

            # Get player card from history
            player_card = self._get_value_for_player(past_round_state.player_cards, my_name)
            player_card_value = player_card.value if player_card else "?"

            history_component = GamePromptComponent(
                game_name=self.game_name,
                component_name="round_history",
                params={
                    "round": str(round_idx),
                    "player_card": player_card_value,
                    "player_actions": player_actions_str,
                    "opponent_actions": opponent_actions_str,
                    "winner": winner_str,
                    "player_winnings": str(player_winnings),
                    "currency": self.configs.keywords.get("currency", "chips"),
                },
            )
            setup.append(history_component)

        return setup

    def _get_generate_action_setup(
        self, state: KuhnPokerGameState
    ) -> list[PromptComponent]:
        setup_components = self.__get_game_setup_prompt_components(state)
        return setup_components

    def _get_generate_action_prompt_component(
        self, state: KuhnPokerGameState
    ) -> PromptComponent:
        round_state = state.current_round_state
        my_name = self.player.name

        # Use player_bets to find all players (player_cards may have empty values)
        players = list(round_state.player_bets.keys())

        # Find my player and opponent by name
        my_player = self._find_player_in_dict(round_state.player_bets, my_name)
        if my_player is None:
            raise ValueError(f"Could not find player {my_name} in round state")

        opponent = None
        for p in players:
            if p.name != my_name:
                opponent = p
                break

        if opponent is None:
            raise ValueError("Could not find opponent in round state")

        # Check if opponent has bet more than me
        opponent_bet = round_state.player_bets.get(opponent, 0)
        my_bet = round_state.player_bets.get(my_player, 0)
        opponent_has_bet = opponent_bet > my_bet

        if opponent_has_bet:
            # Opponent has bet, I need to call or fold
            bet_diff = opponent_bet - my_bet
            return GamePromptComponent(
                game_name=self.game_name,
                component_name="action_call_or_fold",
                params={
                    "bet_amount": str(bet_diff),
                    "currency": self.configs.keywords.get("currency", "chips"),
                },
            )
        else:
            # I can check or bet
            return GamePromptComponent(
                game_name=self.game_name,
                component_name="action_check_or_bet",
                params={
                    "bet_amount": str(state.game_config.bet_amount),
                    "currency": self.configs.keywords.get("currency", "chips"),
                },
            )

    def _get_generate_inner_emotion_setup(
        self, state: KuhnPokerGameState
    ) -> list[PromptComponent]:
        setup_components = self.__get_game_setup_prompt_components(state)

        # Get the action that was just taken
        my_action = self._get_value_for_player(
            state.current_round_state.actions, self.player.name
        )
        if my_action:
            post_action_component = GamePromptComponent(
                game_name=self.game_name,
                component_name="post_action",
                params={"action": my_action.action_type.value.upper()},
            )
            setup_components.append(post_action_component)

        return setup_components

    def _get_generate_outer_emotion_setup(
        self, state: KuhnPokerGameState
    ) -> list[PromptComponent]:
        setup_components = self.__get_game_setup_prompt_components(state)

        # Get the action that was just taken
        my_action = self._get_value_for_player(
            state.current_round_state.actions, self.player.name
        )
        if my_action:
            post_action_component = GamePromptComponent(
                game_name=self.game_name,
                component_name="post_action",
                params={"action": my_action.action_type.value.upper()},
            )
            setup_components.append(post_action_component)

        return setup_components
