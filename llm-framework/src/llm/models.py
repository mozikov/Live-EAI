from dataclasses import dataclass
from enum import Enum


class ModelProvider(str, Enum):
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    OPENROUTER = "openrouter"


@dataclass
class LLM:
    model_provider: ModelProvider
    model_name: str
