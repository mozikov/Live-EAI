from src.games.public_goods import PublicGoodsAction, PublicGoodsAgent, PublicGoodsGameState
from src.llm.prompts import GamePromptComponent, PromptComponent
from src.llm_agent import LLMAgent


class PublicGoodsLLMAgent(LLMAgent, PublicGoodsAgent):
    game_name: str = "public_goods"

    check_emotion_after_round: bool = True
    check_emotion_after_player_turn: bool = False

    @property
    def action_class(self) -> type[PublicGoodsAction]:
        return PublicGoodsAction

    def __get_game_setup_prompt_components(
        self, state: PublicGoodsGameState
    ) -> list[PromptComponent]:
        num_players = len(state.current_round_state.player_tokens)
        setup: list[PromptComponent] = [
            GamePromptComponent(
                game_name=self.game_name,
                component_name="intro",
                params={
                    "coplayer": self.configs.keywords["coplayer"],
                    "num_coplayers": str(num_players),
                },
            ),
            GamePromptComponent(
                game_name=self.game_name,
                component_name="rules",
                params={
                    "coplayer": self.configs.keywords["coplayer"],
                    "currency": self.configs.keywords["currency"],
                    "multiplier": str(state.game_config.multiplier),
                    "num_coplayers": str(num_players),
                },
            ),
        ]

        for round_state in state.history:
            tokens_per_player = ", ".join(
                f"{player.name}: {tokens}" for player, tokens in round_state.player_tokens.items()
            )
            contributions_per_player = ", ".join(
                f"{player.name}: {contribution}"
                for player, contribution in round_state.player_contributions.items()
            )
            round_summary = GamePromptComponent(
                game_name=self.game_name,
                component_name="round_summary",
                params={
                    "coplayer": self.configs.keywords["coplayer"],
                    "currency": self.configs.keywords["currency"],
                    "round": str(round_state.round_num),
                    "public_pot": str(round_state.public_pot),
                    "contribution": str(round_state.player_contributions[self.player]),
                    "tokens": str(round_state.player_tokens[self.player]),
                    "tokens_per_player": tokens_per_player,
                    "contributions_per_player": contributions_per_player,
                },
            )
            setup.append(round_summary)

        return setup

    def _get_generate_action_setup(self, state: PublicGoodsGameState) -> list[PromptComponent]:
        setup_components = self.__get_game_setup_prompt_components(state)
        return setup_components

    def _get_generate_action_prompt_component(
        self, state: PublicGoodsGameState
    ) -> PromptComponent:
        return GamePromptComponent(
            game_name=self.game_name,
            component_name="round_question",
            params={
                "currency": self.configs.keywords["currency"],
                "round": str(state.current_round_state.round_num),
                "tokens": str(state.current_round_state.player_tokens[self.player]),
            },
        )

    def _get_generate_inner_emotion_setup(
        self, state: PublicGoodsGameState
    ) -> list[PromptComponent]:
        setup_components = self.__get_game_setup_prompt_components(state)
        post_action_component = GamePromptComponent(
            game_name=self.game_name,
            component_name="post_action",
            params={
                "currency": self.configs.keywords["currency"],
                "contribution": str(state.current_round_state.player_contributions[self.player]),
            },
        )
        setup_components.append(post_action_component)
        return setup_components

    def _get_generate_outer_emotion_setup(
        self, state: PublicGoodsGameState
    ) -> list[PromptComponent]:
        setup_components = self.__get_game_setup_prompt_components(state)
        post_action_component = GamePromptComponent(
            game_name=self.game_name,
            component_name="post_action",
            params={
                "currency": self.configs.keywords["currency"],
                "contribution": str(state.current_round_state.player_contributions[self.player]),
            },
        )
        setup_components.append(post_action_component)
        return setup_components
