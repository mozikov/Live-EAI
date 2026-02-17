from langchain_core.language_models import BaseChatModel
from langchain_openai import ChatOpenAI
from pydantic import SecretStr

from src.config import settings

from . import PromptRunner


class OpenRouterPromptRunner(PromptRunner):
    def _build_model(self, model_name: str) -> BaseChatModel:
        key = settings.OPENROUTER_API_KEY
        url = settings.OPENROUTER_BASE_URL

        if key is None:
            raise ValueError("OPENROUTER_API_KEY is not set")

        model = ChatOpenAI(
            model=model_name,
            base_url=str(url),
            api_key=SecretStr(key),
            http_client=self._create_http_client(),
        )
        return model
