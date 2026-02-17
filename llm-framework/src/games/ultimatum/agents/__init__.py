from enum import Enum

from src.base import Emotion, EmotionName, GameLogger
from src.config import LLMAgentConfigs
from src.llm.models import LLM
from src.llm.prompt_runner import prompt_runner_factory

from .llm import ProposerLLMAgent, ResponderLLMAgent
from .simple import (
    AltruisticAgent,
    AlwaysAgreeAgent,
    AlwaysDisagreeAgent,
    FairAgent,
    FairResponderAgent,
    GreedyAgent,
    StrategicAgent,
)


class UltimatumAgentType(str, Enum):
    # Proposer
    PROPOSER_LLM = "proposer_llm"
    GREEDY = "greedy"
    ALTRUISTIC = "altruistic"
    FAIR = "fair"
    STRATEGIC = "strategic"

    # Responder
    RESPONDER_LLM = "responder_llm"
    ALWAYS_AGREE = "always_agree"
    ALWAYS_DISAGREE = "always_disagree"
    FAIR_RESPONDER = "fair_responder"


def agent_factory(
    agent_type: UltimatumAgentType,
    raw_agent_configs: dict,
    game_logger: GameLogger,
    session_id: str | None = None,
    user_id: str | None = None,
    game_name: str | None = None,
):
    # Proposer
    if agent_type == UltimatumAgentType.PROPOSER_LLM:
        agent_configs = LLMAgentConfigs(**raw_agent_configs)
        llm = LLM(model_provider=agent_configs.model_provider, model_name=agent_configs.model_name)
        prompt_runner = prompt_runner_factory(llm, session_id, user_id, game_name)
        emotion = Emotion(
            name=EmotionName(agent_configs.emotion_name),
            reason=agent_configs.emotion_reason,
        )
        return ProposerLLMAgent(
            configs=agent_configs,
            prompt_runner=prompt_runner,
            emotion=emotion,
            game_logger=game_logger,
        )
    if agent_type == UltimatumAgentType.GREEDY:
        return GreedyAgent()
    if agent_type == UltimatumAgentType.ALTRUISTIC:
        return AltruisticAgent()
    if agent_type == UltimatumAgentType.FAIR:
        return FairAgent()
    if agent_type == UltimatumAgentType.STRATEGIC:
        return StrategicAgent()

    # Responder
    if agent_type == UltimatumAgentType.RESPONDER_LLM:
        agent_configs = LLMAgentConfigs(**raw_agent_configs)
        llm = LLM(model_provider=agent_configs.model_provider, model_name=agent_configs.model_name)
        prompt_runner = prompt_runner_factory(llm, session_id, user_id, game_name)
        emotion = Emotion(
            name=EmotionName(agent_configs.emotion_name),
            reason=agent_configs.emotion_reason,
        )
        return ResponderLLMAgent(
            configs=agent_configs,
            prompt_runner=prompt_runner,
            emotion=emotion,
            game_logger=game_logger,
        )
    if agent_type == UltimatumAgentType.ALWAYS_AGREE:
        return AlwaysAgreeAgent()
    if agent_type == UltimatumAgentType.ALWAYS_DISAGREE:
        return AlwaysDisagreeAgent()
    if agent_type == UltimatumAgentType.FAIR_RESPONDER:
        return FairResponderAgent()
