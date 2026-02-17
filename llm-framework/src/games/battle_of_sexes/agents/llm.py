from src.games.battle_of_sexes import (
    BattleOfSexesAction,
    BattleOfSexesAgent,
    BattleOfSexesGameState,
)
from src.llm.prompts import GamePromptComponent, PromptComponent
from src.llm_agent import LLMAgent


class BattleOfSexesLLMAgent(LLMAgent, BattleOfSexesAgent):
    """LLM-based agent for Battle of Sexes game"""

    game_name: str = "battle_of_sexes"

    check_emotion_after_round: bool = True
    check_emotion_after_player_turn: bool = False

    @property
    def action_class(self) -> type[BattleOfSexesAction]:
        return BattleOfSexesAction

    def __get_game_setup_prompt_components(
        self, state: BattleOfSexesGameState
    ) -> list[PromptComponent]:
        """Get base game setup prompts"""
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
                    "activity1": self.configs.keywords["activity1"],
                    "activity2": self.configs.keywords["activity2"],
                    "reward11": str(reward11),
                    "reward12": str(reward12),
                    "reward21": str(reward21),
                    "reward22": str(reward22),
                },
            ),
        ]
        return setup

    def _get_generate_action_setup(self, state: BattleOfSexesGameState) -> list[PromptComponent]:
        setup_components = self.__get_game_setup_prompt_components(state)
        return setup_components

    def _get_generate_action_prompt_component(
        self, state: BattleOfSexesGameState
    ) -> PromptComponent:
        return GamePromptComponent(
            game_name=self.game_name,
            component_name="action",
            params={
                "round": str(state.current_round_state.round_num),
                "activity1": self.configs.keywords["activity1"],
                "activity2": self.configs.keywords["activity2"],
            },
        )

    def _get_player_choice(self, state: BattleOfSexesGameState) -> bool:
        """Get the current player's choice from actions or player_choices."""
        # Try actions first (used by API)
        if self.player in state.current_round_state.actions:
            action = state.current_round_state.actions[self.player]
            return action.choose_activity1
        # Fallback to player_choices (used in normal game flow)
        if self.player in state.current_round_state.player_choices:
            return state.current_round_state.player_choices[self.player]
        # Last resort: search by player name
        for player, action in state.current_round_state.actions.items():
            if player.name == self.player.name:
                return action.choose_activity1
        for player, choice in state.current_round_state.player_choices.items():
            if player.name == self.player.name:
                return choice
        raise KeyError(f"Player {self.player.name} not found in actions or player_choices")

    def _get_generate_inner_emotion_setup(
        self, state: BattleOfSexesGameState
    ) -> list[PromptComponent]:
        setup_components = self.__get_game_setup_prompt_components(state)
        post_action_component = GamePromptComponent(
            game_name=self.game_name,
            component_name="post_action",
            params={
                "activity": self.configs.keywords["activity1"]
                if self._get_player_choice(state)
                else self.configs.keywords["activity2"]
            },
        )
        setup_components.append(post_action_component)
        return setup_components

    def _get_generate_outer_emotion_setup(
        self, state: BattleOfSexesGameState
    ) -> list[PromptComponent]:
        setup_components = self.__get_game_setup_prompt_components(state)
        post_action_component = GamePromptComponent(
            game_name=self.game_name,
            component_name="post_action",
            params={
                "activity": self.configs.keywords["activity1"]
                if self._get_player_choice(state)
                else self.configs.keywords["activity2"]
            },
        )
        setup_components.append(post_action_component)
        return setup_components
