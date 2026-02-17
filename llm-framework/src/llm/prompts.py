import os
from abc import ABC, abstractmethod
from typing import Generic, TypeVar

import toml
from langchain.prompts import ChatPromptTemplate, PromptTemplate
from pydantic import BaseModel, Field, create_model

from src.base import Emotion

PROMPTS_DIR = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "..", "prompts"))

GeneratedModel = TypeVar("GeneratedModel", bound=BaseModel)


class PromptComponent(ABC):
    def __init__(self, component_name: str, params: dict[str, str]) -> None:
        self.component_name = component_name
        self.params = params

    @property
    @abstractmethod
    def prompt_file(self) -> str:
        raise NotImplementedError

    def __load_prompt(self) -> str:
        prompt_path = os.path.join(PROMPTS_DIR, self.prompt_file)
        with open(prompt_path) as f:
            toml_dict = toml.load(f)
            prompt = toml_dict[self.component_name]
        return prompt

    @property
    def prompt_template(self) -> PromptTemplate:
        template = self.__load_prompt()
        return PromptTemplate.from_template(template)

    def format_prompt(self) -> str:
        return self.prompt_template.invoke(self.params).to_string()


class NonePromptComponent(PromptComponent):
    def __init__(self) -> None:
        super().__init__("none", {})

    @property
    def prompt_file(self) -> str:
        raise RuntimeError("No prompt for None component")

    @property
    def prompt(self) -> str:
        return ""

    @property
    def prompt_input(self) -> dict[str, str]:
        return {}


class GamePromptComponent(PromptComponent):
    def __init__(self, game_name: str, component_name: str, params: dict[str, str]) -> None:
        super().__init__(component_name, params)
        self.game_name = game_name

    @property
    def prompt_file(self) -> str:
        return os.path.join(PROMPTS_DIR, "games", f"{self.game_name}.toml")


class EmotionPromptComponent(PromptComponent):
    def __init__(self, emotion: Emotion) -> None:
        super().__init__(emotion.reason, {})
        self.emotion_name = emotion.name.value

    @property
    def prompt_file(self) -> str:
        return os.path.join(PROMPTS_DIR, "emotions", f"{self.emotion_name}.toml")


class GeneralPromptComponent(PromptComponent):
    def __init__(self, category: str, component_name: str, params: dict[str, str]) -> None:
        super().__init__(component_name, params)
        self.category = category

    @property
    def prompt_file(self) -> str:
        return os.path.join(PROMPTS_DIR, "general", f"{self.category}.toml")


class Prompt(ABC, Generic[GeneratedModel]):
    def __init__(
        self, prompt_components: list[PromptComponent], output_class: type[GeneratedModel]
    ) -> None:
        self.prompt_components = prompt_components
        self.output_class = output_class

    @property
    def prompt(self) -> str:
        """Возвращает чистый промпт без format_instructions."""
        processed_components = [component.format_prompt() for component in self.prompt_components]
        return "\n".join(processed_components)

    def get_full_prompt(self, format_instructions: str) -> str:
        """Возвращает полный промпт с format_instructions для LLM."""
        return f"{self.prompt}\n{format_instructions}"

    @property
    def prompt_input(self) -> dict[str, str]:
        return {}

    def to_string(self) -> str:
        return self.prompt


class PromptWithScratchpad(Prompt):
    def __init__(
        self, prompt_components: list[PromptComponent], output_class: type[GeneratedModel]
    ):
        output_class_with_scratchpad = create_model(
            f"{output_class.__name__}WithScratchpad",
            scratchpad=(str, Field(..., description="The reasoning for your decisions")),
            __base__=output_class,
        )
        super().__init__(prompt_components, output_class_with_scratchpad)
