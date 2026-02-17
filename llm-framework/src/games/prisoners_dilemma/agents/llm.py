from src.games.prisoners_dilemma import (
    PrisonersDilemmaAction,
    PrisonersDilemmaAgent,
    PrisonersDilemmaGameState,
)
from src.llm.prompts import GamePromptComponent, PromptComponent
from src.llm_agent import LLMAgent


class PrisonersDilemmaLLMAgent(LLMAgent, PrisonersDilemmaAgent):
    game_name: str = "prisoners_dilemma"

    check_emotion_after_round: bool = True
    check_emotion_after_player_turn: bool = False

    @property
    def action_class(self) -> type[PrisonersDilemmaAction]:
        return PrisonersDilemmaAction

    def _get_player_cooperated(self, state: PrisonersDilemmaGameState) -> bool:
        """Get current player's cooperation choice from actions or player_cooperated."""
        # Try actions first (used by API)
        if self.player in state.current_round_state.actions:
            action = state.current_round_state.actions[self.player]
            return action.cooperate
        # Try player_cooperated (used in normal game flow)
        if self.player in state.current_round_state.player_cooperated:
            return state.current_round_state.player_cooperated[self.player]
        # Fallback: search by player name in actions
        for player, action in state.current_round_state.actions.items():
            if player.name == self.player.name:
                return action.cooperate
        # Fallback: search by player name in player_cooperated
        for player, cooperated in state.current_round_state.player_cooperated.items():
            if player.name == self.player.name:
                return cooperated
        raise KeyError(f"Player {self.player.name} not found in actions or player_cooperated")

    def _get_player_reward_from_round(self, round_state, player_name: str):
        """Get player reward from a round state, searching by name."""
        for player, reward in round_state.player_rewards.items():
            if player.name == player_name:
                return reward
        raise KeyError(f"Player {player_name} not found in player_rewards")

    def __get_game_setup_prompt_components(
        self, state: PrisonersDilemmaGameState
    ) -> list[PromptComponent]:
        (reward11, reward12, reward21, reward22) = state.game_config.reward_map.values()
        setup: list[PromptComponent] = [
            GamePromptComponent(
                game_name=self.game_name,
                component_name="intro",
                params={"coplayer": self.configs.keywords["coplayer"]},
            ),
            GamePromptComponent(
                game_name=self.game_name,
                component_name="rules",
                params={
                    "coplayer": self.configs.keywords["coplayer"],
                    "currency": self.configs.keywords["currency"],
                    "move1": self.configs.keywords["move1"],
                    "move2": self.configs.keywords["move2"],
                    "reward11": str(reward11),
                    "reward12": str(reward12),
                    "reward21": str(reward21),
                    "reward22": str(reward22),
                },
            ),
        ]

        for round, past_round_state in enumerate(state.history):
            player_choices = {}
            for player, cooperated in past_round_state.player_cooperated.items():
                move = (
                    self.configs.keywords["move1"]
                    if cooperated
                    else self.configs.keywords["move2"]
                )
                player_choices[player.name] = move

            opponent_move = player_choices[
                [name for name in player_choices if name != self.player.name][0]
            ]
            opponent_name = [name for name in player_choices if name != self.player.name][0]

            history_component = GamePromptComponent(
                game_name=self.game_name,
                component_name="round_history",
                params={
                    "round": str(round),
                    "player_move": player_choices[self.player.name],
                    "opponent_move": opponent_move,
                    "player_reward": str(self._get_player_reward_from_round(past_round_state, self.player.name)),
                    "opponent_reward": str(self._get_player_reward_from_round(past_round_state, opponent_name)),
                    "currency": self.configs.keywords["currency"],
                },
            )
            setup.append(history_component)

        return setup

    def _get_generate_action_setup(
        self, state: PrisonersDilemmaGameState
    ) -> list[PromptComponent]:
        setup_components = self.__get_game_setup_prompt_components(state)
        return setup_components

    def _get_generate_action_prompt_component(
        self, state: PrisonersDilemmaGameState
    ) -> PromptComponent:
        return GamePromptComponent(
            game_name=self.game_name,
            component_name="action",
            params={
                "round": str(state.current_round_state.round_num),
                "move1": self.configs.keywords["move1"],
                "move2": self.configs.keywords["move2"],
            },
        )

    def _get_generate_inner_emotion_setup(
        self, state: PrisonersDilemmaGameState
    ) -> list[PromptComponent]:
        setup_components = self.__get_game_setup_prompt_components(state)
        post_action_component = GamePromptComponent(
            game_name=self.game_name,
            component_name="post_action",
            params={
                "move": self.configs.keywords["move1"]
                if self._get_player_cooperated(state)
                else self.configs.keywords["move2"]
            },
        )
        setup_components.append(post_action_component)
        return setup_components

    def _get_generate_outer_emotion_setup(
        self, state: PrisonersDilemmaGameState
    ) -> list[PromptComponent]:
        setup_components = self.__get_game_setup_prompt_components(state)
        post_action_component = GamePromptComponent(
            game_name=self.game_name,
            component_name="post_action",
            params={
                "move": self.configs.keywords["move1"]
                if self._get_player_cooperated(state)
                else self.configs.keywords["move2"]
            },
        )
        setup_components.append(post_action_component)
        return setup_components
