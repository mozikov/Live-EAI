from abc import ABC, abstractmethod

import httpx
from langchain.output_parsers import OutputFixingParser, PydanticOutputParser
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import HumanMessage

from src.config import settings
from src.llm.models import LLM, ModelProvider
from src.llm.prompts import GeneratedModel, Prompt

NUM_RETRIES = 3


class ProxiedPromptRunnerMixin:
    def _create_http_client(self) -> httpx.Client:
        proxy_url = settings.SOCKS5_PROXY
        if not proxy_url:
            return httpx.Client()

        return httpx.Client(proxies={"http://": proxy_url, "https://": proxy_url})


class PromptRunner(ABC, ProxiedPromptRunnerMixin):
    def __init__(
        self,
        model_name: str,
        session_id: str | None = None,
        user_id: str | None = None,
        game_name: str | None = None,
    ) -> None:
        self.model_name = model_name
        self._model = self._build_model(model_name)
        self.session_id = session_id
        self.user_id = user_id
        self.game_name = game_name

    @abstractmethod
    def _build_model(self, model_name: str) -> BaseChatModel:
        pass

    def run_prompt(self, prompt: Prompt[GeneratedModel]) -> GeneratedModel:
        from src.llm.langfuse_client import get_langfuse_client
        import logging
        logger = logging.getLogger(__name__)

        # Получаем чистый промпт и format_instructions отдельно
        base_prompt = prompt.prompt
        parser = PydanticOutputParser(pydantic_object=prompt.output_class)
        format_instructions = parser.get_format_instructions()
        
        # Формируем полный промпт для LLM
        full_prompt = prompt.get_full_prompt(format_instructions)

        # Получаем LangFuse callback handler, если включен
        langfuse_client = get_langfuse_client()
        callbacks = []
        if langfuse_client.is_enabled():
            callback_handler = langfuse_client.get_callback_handler(
                session_id=self.session_id,
                user_id=self.user_id,
                metadata={
                    "game_name": self.game_name,
                    "model_name": self.model_name,
                    "prompt_type": prompt.__class__.__name__,
                },
            )
            if callback_handler:
                callbacks = [callback_handler]
                logger.info(f"📊 LangFuse tracing enabled: session_id={self.session_id}, user_id={self.user_id}, game={self.game_name}")
            else:
                logger.warning("⚠️ LangFuse callback handler is None")
        else:
            logger.debug("⚠️ LangFuse is not enabled")

        # Передаём готовый промпт напрямую в модель
        message = HumanMessage(content=full_prompt)
        raw_response = self._model.invoke([message], config={"callbacks": callbacks})
        
        # Парсим ответ с возможностью автоисправления
        output_fixer = OutputFixingParser.from_llm(
            llm=self._model, parser=parser, max_retries=NUM_RETRIES
        )
        response = output_fixer.parse(raw_response.content)

        # Отправляем данные в LangFuse
        if langfuse_client.is_enabled():
            langfuse_client.flush()

        return response


def prompt_runner_factory(
    model: LLM,
    session_id: str | None = None,
    user_id: str | None = None,
    game_name: str | None = None,
) -> PromptRunner:
    model_provider = model.model_provider
    if model_provider == ModelProvider.OPENAI:
        from src.llm.prompt_runner.openai import OpenAIPromptRunner

        return OpenAIPromptRunner(
            model.model_name,
            session_id=session_id,
            user_id=user_id,
            game_name=game_name,
        )
    if model_provider == ModelProvider.ANTHROPIC:
        from src.llm.prompt_runner.anthropic import AnthropicPromptRunner

        return AnthropicPromptRunner(
            model.model_name,
            session_id=session_id,
            user_id=user_id,
            game_name=game_name,
        )
    if model_provider == ModelProvider.OPENROUTER:
        from src.llm.prompt_runner.openrouter import OpenRouterPromptRunner

        return OpenRouterPromptRunner(
            model.model_name,
            session_id=session_id,
            user_id=user_id,
            game_name=game_name,
        )
    raise ValueError(f"Unknown model provider: {model_provider}")
