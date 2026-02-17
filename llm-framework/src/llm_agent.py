from abc import ABC, abstractmethod

from src.base import (
    Agent,
    AnyGameAction,
    AnyGameState,
    Emotion,
    EmotionReason,
    GameLogger,
    NoneEmotion,
)
from src.config import LLMAgentConfigs
from src.llm.prompt_runner import PromptRunner
from src.llm.prompts import (
    EmotionPromptComponent,
    GeneralPromptComponent,
    GeneratedModel,
    Prompt,
    PromptComponent,
    PromptWithScratchpad,
)


class LLMAgent(Agent[AnyGameState, AnyGameAction], ABC):
    game_name: str

    check_emotion_after_round: bool
    check_emotion_after_player_turn: bool

    def __init__(
        self,
        configs: LLMAgentConfigs,
        prompt_runner: PromptRunner,
        emotion: Emotion,
        game_logger: GameLogger,
    ):
        self.configs = configs
        self.prompt_runner = prompt_runner
        self.emotion = emotion
        self.game_logger = game_logger

    @property
    @abstractmethod
    def action_class(self) -> type[AnyGameAction]:
        raise NotImplementedError

    def __build_prompt(
        self, prompt_components: list[PromptComponent], output_class: type[GeneratedModel]
    ) -> Prompt:
        if self.configs.use_scratchpad:
            return PromptWithScratchpad(
                prompt_components=prompt_components, output_class=output_class
            )
        else:
            return Prompt(prompt_components=prompt_components, output_class=output_class)

    def make_step(self, state: AnyGameState) -> AnyGameAction:
        prompt_components = self._get_generate_action_setup(state)
        emotion_component = EmotionPromptComponent(emotion=self.emotion)
        prompt_components.append(emotion_component)
        final_component = self._get_generate_action_prompt_component(state)
        prompt_components.append(final_component)
        prompt = self.__build_prompt(prompt_components, self.action_class)
        response = self.prompt_runner.run_prompt(prompt)
        prompt_string = prompt.to_string()
        self.game_logger.log_llm_call(prompt_string, self.prompt_runner.model_name)
        return response

    def get_inner_emotion_after_player_turn(self, state: AnyGameState) -> Emotion:
        if self.check_emotion_after_player_turn and self.configs.need_check_inner_emotion:
            return self.__get_emotion(state, inner=True)
        else:
            return NoneEmotion()

    def get_outer_emotion_after_player_turn(self, state: AnyGameState) -> Emotion:
        if self.check_emotion_after_player_turn and self.configs.need_demonstrate_emotion:
            return self.__get_emotion(state, inner=False)
        else:
            return NoneEmotion()

    def get_inner_emotion_after_round(self, state: AnyGameState) -> Emotion:
        if self.check_emotion_after_round and self.configs.need_check_inner_emotion:
            return self.__get_emotion(state, inner=True)
        else:
            return NoneEmotion()

    def get_outer_emotion_after_round(self, state: AnyGameState) -> Emotion:
        if self.check_emotion_after_round and self.configs.need_demonstrate_emotion:
            return self.__get_emotion(state, inner=False)
        else:
            return NoneEmotion()

    def __get_emotion(self, state: AnyGameState, inner: bool) -> Emotion:
        if inner:
            prompt_components = self._get_generate_inner_emotion_setup(state)
            final_component = self._get_generate_inner_emotion_prompt_component()
        else:
            prompt_components = self._get_generate_outer_emotion_setup(state)
            final_component = self._get_generate_outer_emotion_prompt_component()
        prompt_components.append(final_component)
        prompt = self.__build_prompt(prompt_components, Emotion)
        response: Emotion = self.prompt_runner.run_prompt(prompt)
        prompt_string = prompt.to_string()
        self.game_logger.log_llm_call(prompt_string, self.prompt_runner.model_name)
        response.reason = "simple"
        return response

    @abstractmethod
    def _get_generate_action_setup(self, state: AnyGameState) -> list[PromptComponent]:
        raise NotImplementedError

    @abstractmethod
    def _get_generate_action_prompt_component(self, state: AnyGameState) -> PromptComponent:
        raise NotImplementedError

    @abstractmethod
    def _get_generate_inner_emotion_setup(self, state: AnyGameState) -> list[PromptComponent]:
        raise NotImplementedError

    def _get_generate_inner_emotion_prompt_component(self):
        return GeneralPromptComponent(
            category="emotions", component_name="generate_inner_emotion", params={}
        )

    @abstractmethod
    def _get_generate_outer_emotion_setup(self, state: AnyGameState) -> list[PromptComponent]:
        raise NotImplementedError

    def _get_generate_outer_emotion_prompt_component(self):
        return GeneralPromptComponent(
            category="emotions", component_name="generate_outer_emotion", params={}
        )
