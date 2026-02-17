from dataclasses import dataclass

from pydantic import HttpUrl
from pydantic_settings import BaseSettings, SettingsConfigDict

from src.llm.models import ModelProvider


@dataclass
class LLMAgentConfigs:
    model_provider: ModelProvider
    model_name: str
    emotion_name: str
    emotion_reason: str
    use_scratchpad: bool
    need_check_inner_emotion: bool
    need_demonstrate_emotion: bool
    keywords: dict[str, str]


@dataclass
class PlayerConfig:
    role: str
    agent_type: str
    agent_configs: dict


@dataclass
class RunConfig:
    game_name: str
    game_config: dict
    players: dict[str, PlayerConfig]
    is_multi_run: bool
    multi_run_configs: dict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")

    OPENAI_API_KEY: str | None = None
    OPENAI_BASE_URL: HttpUrl | None = None

    ANTHROPIC_API_KEY: str | None = None
    ANTHROPIC_BASE_URL: HttpUrl | None = None

    OPENROUTER_API_KEY: str | None = None
    OPENROUTER_BASE_URL: HttpUrl | None = None

    SOCKS5_PROXY: str | None = None

    # LangFuse settings
    LANGFUSE_PUBLIC_KEY: str | None = None
    LANGFUSE_SECRET_KEY: str | None = None
    LANGFUSE_HOST: str | None = None
    LANGFUSE_ENABLED: bool = False


settings = Settings()  # type: ignore
