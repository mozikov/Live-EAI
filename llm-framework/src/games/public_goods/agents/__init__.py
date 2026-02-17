from enum import Enum

from src.base import Emotion, EmotionName, GameLogger
from src.config import LLMAgentConfigs
from src.llm.models import LLM
from src.llm.prompt_runner import prompt_runner_factory

from .llm import PublicGoodsLLMAgent
from .simple import (
    AltruisticAgent,
    FairAgent,
    GreedyAgent,
    RandomAgent,
    ReciprocatorAgent,
)


class PublicGoodsAgentType(str, Enum):
    LLM = "llm"
    ALTRUISTIC = "altruistic"
    GREEDY = "greedy"
    FAIR = "fair"
    RECIPROCATOR = "reciprocator"
    RANDOM = "random"


def agent_factory(
    agent_type: PublicGoodsAgentType,
    raw_agent_configs: dict,
    game_logger: GameLogger,
    session_id: str | None = None,
    user_id: str | None = None,
    game_name: str | None = None,
):
    if agent_type == PublicGoodsAgentType.LLM:
        agent_configs = LLMAgentConfigs(**raw_agent_configs)
        llm = LLM(model_provider=agent_configs.model_provider, model_name=agent_configs.model_name)
        prompt_runner = prompt_runner_factory(llm, session_id, user_id, game_name)
        emotion = Emotion(
            name=EmotionName(agent_configs.emotion_name),
            reason=agent_configs.emotion_reason,
        )
        return PublicGoodsLLMAgent(
            configs=agent_configs,
            prompt_runner=prompt_runner,
            emotion=emotion,
            game_logger=game_logger,
        )
    if agent_type == PublicGoodsAgentType.ALTRUISTIC:
        return AltruisticAgent()
    if agent_type == PublicGoodsAgentType.GREEDY:
        return GreedyAgent()
    if agent_type == PublicGoodsAgentType.FAIR:
        return FairAgent()
    if agent_type == PublicGoodsAgentType.RECIPROCATOR:
        return ReciprocatorAgent()
    if agent_type == PublicGoodsAgentType.RANDOM:
        return RandomAgent()
