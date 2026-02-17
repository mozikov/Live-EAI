from src.games.ultimatum import (
    ProposeAction,
    ProposerAgent,
    RespondAction,
    ResponderAgent,
    UltimatumGameState,
)
from src.llm.prompts import GamePromptComponent, PromptComponent
from src.llm_agent import LLMAgent


class ProposerLLMAgent(LLMAgent, ProposerAgent):
    game_name: str = "ultimatum"

    check_emotion_after_round: bool = True
    check_emotion_after_player_turn: bool = False

    @property
    def action_class(self) -> type[ProposeAction]:
        return ProposeAction

    def __get_game_setup_prompt_components(
        self, state: UltimatumGameState
    ) -> list[PromptComponent]:
        return [
            GamePromptComponent(game_name=self.game_name, component_name="intro", params={
                "coplayer": self.configs.keywords["coplayer"],
            }),
            GamePromptComponent(
                game_name=self.game_name,
                component_name="proposer_rules",
                params={
                    "coplayer": self.configs.keywords["coplayer"],
                    "total_sum": str(state.game_config.total_sum),
                },
            ),
        ]

    def _get_generate_action_setup(self, state: UltimatumGameState) -> list[PromptComponent]:
        setup_components = self.__get_game_setup_prompt_components(state)
        return setup_components

    def _get_generate_action_prompt_component(self, state: UltimatumGameState) -> PromptComponent:
        return GamePromptComponent(
            game_name=self.game_name,
            component_name="proposer_action",
            params={},
        )

    def _get_generate_inner_emotion_setup(
        self, state: UltimatumGameState
    ) -> list[PromptComponent]:
        setup_components = self.__get_game_setup_prompt_components(state)
        post_action_component = GamePromptComponent(
            game_name=self.game_name,
            component_name="proposer_post_action",
            params={
                "total_sum": str(state.game_config.total_sum),
                "proposer_takes": str(state.current_round_state.proposer_takes),
                "responder_takes": str(state.current_round_state.responder_takes),
                "coplayer": self.configs.keywords["coplayer"],
            },
        )
        setup_components.append(post_action_component)
        return setup_components

    def _get_generate_outer_emotion_setup(
        self, state: UltimatumGameState
    ) -> list[PromptComponent]:
        setup_components = self.__get_game_setup_prompt_components(state)
        post_action_component = GamePromptComponent(
            game_name=self.game_name,
            component_name="proposer_post_action",
            params={
                "total_sum": str(state.game_config.total_sum),
                "proposer_takes": str(state.current_round_state.proposer_takes),
                "responder_takes": str(state.current_round_state.responder_takes),
                "coplayer": self.configs.keywords["coplayer"],
            },
        )
        setup_components.append(post_action_component)
        return setup_components


class ResponderLLMAgent(LLMAgent, ResponderAgent):
    game_name: str = "ultimatum"

    check_emotion_after_round: bool = True
    check_emotion_after_player_turn: bool = False

    @property
    def action_class(self) -> type[RespondAction]:
        return RespondAction

    def __get_game_setup_prompt_components(
        self, state: UltimatumGameState
    ) -> list[PromptComponent]:
        return [
            GamePromptComponent(game_name=self.game_name, component_name="intro", params={
                "coplayer": self.configs.keywords["coplayer"],
            }),
            GamePromptComponent(
                game_name=self.game_name,
                component_name="responder_rules",
                params={
                    "coplayer": self.configs.keywords["coplayer"],
                    "total_sum": str(state.game_config.total_sum),
                },
            ),
            GamePromptComponent(
                game_name=self.game_name,
                component_name="proposers_proposal",
                params={
                    "coplayer": self.configs.keywords["coplayer"],
                    "total_sum": str(state.game_config.total_sum),
                    "responder_takes": str(state.current_round_state.responder_takes),
                    "proposer_takes": str(state.current_round_state.proposer_takes),
                },
            ),
        ]

    def _get_generate_action_setup(self, state: UltimatumGameState) -> list[PromptComponent]:
        setup_components = self.__get_game_setup_prompt_components(state)
        return setup_components

    def _get_generate_action_prompt_component(self, state: UltimatumGameState) -> PromptComponent:
        prompt_component = GamePromptComponent(
            game_name=self.game_name,
            component_name="responder_action",
            params={},
        )
        return prompt_component

    def _get_generate_inner_emotion_setup(
        self, state: UltimatumGameState
    ) -> list[PromptComponent]:
        setup_components = self.__get_game_setup_prompt_components(state)
        post_action_component = GamePromptComponent(
            game_name=self.game_name,
            component_name="responder_post_action",
            params={
                "accept_or_reject": "accept"
                if state.current_round_state.responder_agreed
                else "reject",
            },
        )
        setup_components.append(post_action_component)
        return setup_components

    def _get_generate_outer_emotion_setup(
        self, state: UltimatumGameState
    ) -> list[PromptComponent]:
        setup_components = self.__get_game_setup_prompt_components(state)
        post_action_component = GamePromptComponent(
            game_name=self.game_name,
            component_name="responder_post_action",
            params={
                "accept_or_reject": "accept"
                if state.current_round_state.responder_agreed
                else "reject",
            },
        )
        setup_components.append(post_action_component)
        return setup_components
