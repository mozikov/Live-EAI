from time import sleep

from anthropic import InternalServerError
from langchain_anthropic import ChatAnthropic
from langchain_core.language_models import BaseChatModel
from pydantic import SecretStr

from src.config import settings
from src.llm.prompts import GeneratedModel, Prompt

from . import PromptRunner

NUM_API_RETRIES = 5
RETRY_DELAY = 1


class AnthropicPromptRunner(PromptRunner):
    def _build_model(self, model_name: str) -> BaseChatModel:
        key = settings.ANTHROPIC_API_KEY
        url = settings.ANTHROPIC_BASE_URL

        if key is None:
            raise ValueError("ANTHROPIC_API_KEY is not set")

        model = ChatAnthropic(
            model_name=model_name,
            base_url=str(url),
            api_key=SecretStr(key),
            timeout=None,
            stop=None,
        )
        return model

    def run_prompt(self, prompt: Prompt[GeneratedModel]) -> GeneratedModel:
        for attempt in range(NUM_API_RETRIES):
            try:
                return super().run_prompt(prompt)
            except InternalServerError as e:
                if e.status_code != 529:  # 529 is Overloaded
                    raise e
                if attempt == NUM_API_RETRIES - 1:
                    raise e

                sleep(RETRY_DELAY)
                continue
        raise RuntimeError(f"Anthropic API did not succeed after {NUM_API_RETRIES} retries")
