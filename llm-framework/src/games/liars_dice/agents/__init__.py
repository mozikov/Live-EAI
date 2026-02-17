from enum import Enum

from src.base import Emotion, EmotionName, EmotionReason, GameLogger
from src.config import LLMAgentConfigs
from src.llm.models import LLM
from src.llm.prompt_runner import prompt_runner_factory

from .llm import LiarsDiceLLMAgent
from .simple import AlwaysBidHighAgent, AlwaysChallengeAgent


class LiarsDiceAgentType(str, Enum):
    LLM = "llm"
    ALWAYS_BID_HIGH = "always_bid_high"
    ALWAYS_CHALLENGE = "always_challenge"


def agent_factory(
    agent_type: LiarsDiceAgentType,
    raw_agent_configs: dict,
    game_logger: GameLogger,
    session_id: str | None = None,
    user_id: str | None = None,
    game_name: str | None = None,
):
    if agent_type == LiarsDiceAgentType.LLM:
        agent_configs = LLMAgentConfigs(**raw_agent_configs)
        llm = LLM(model_provider=agent_configs.model_provider, model_name=agent_configs.model_name)
        prompt_runner = prompt_runner_factory(llm, session_id, user_id, game_name)
        emotion = Emotion(
            name=EmotionName(agent_configs.emotion_name),
            reason=EmotionReason(agent_configs.emotion_reason),
        )
        return LiarsDiceLLMAgent(
            configs=agent_configs,
            prompt_runner=prompt_runner,
            emotion=emotion,
            game_logger=game_logger,
        )
    if agent_type == LiarsDiceAgentType.ALWAYS_BID_HIGH:
        return AlwaysBidHighAgent()
    if agent_type == LiarsDiceAgentType.ALWAYS_CHALLENGE:
        return AlwaysChallengeAgent()


