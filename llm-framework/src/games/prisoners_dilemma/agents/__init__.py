from enum import Enum

from src.base import Emotion, EmotionName, GameLogger
from src.config import LLMAgentConfigs
from src.llm.models import LLM
from src.llm.prompt_runner import prompt_runner_factory

from .llm import PrisonersDilemmaLLMAgent
from .simple import (
    AlwaysCooperateAgent,
    GrudgerAgent,
    NeverCooperateAgent,
    RandomAgent,
    TitForTatAgent,
)


class PrisonersDilemmaAgentType(str, Enum):
    LLM = "llm"
    ALWAYS_COOPERATE = "always_cooperate"
    NEVER_COOPERATE = "never_cooperate"
    TIT_FOR_TAT = "tit_for_tat"
    GRUDGER = "grudger"
    RANDOM = "random"


def agent_factory(
    agent_type: PrisonersDilemmaAgentType,
    raw_agent_configs: dict,
    game_logger: GameLogger,
    session_id: str | None = None,
    user_id: str | None = None,
    game_name: str | None = None,
):
    if agent_type == PrisonersDilemmaAgentType.LLM:
        agent_configs = LLMAgentConfigs(**raw_agent_configs)
        llm = LLM(model_provider=agent_configs.model_provider, model_name=agent_configs.model_name)
        prompt_runner = prompt_runner_factory(llm, session_id, user_id, game_name)
        emotion = Emotion(
            name=EmotionName(agent_configs.emotion_name),
            reason=agent_configs.emotion_reason,
        )
        return PrisonersDilemmaLLMAgent(
            configs=agent_configs,
            prompt_runner=prompt_runner,
            emotion=emotion,
            game_logger=game_logger,
        )
    if agent_type == PrisonersDilemmaAgentType.ALWAYS_COOPERATE:
        return AlwaysCooperateAgent()
    if agent_type == PrisonersDilemmaAgentType.NEVER_COOPERATE:
        return NeverCooperateAgent()
    if agent_type == PrisonersDilemmaAgentType.TIT_FOR_TAT:
        return TitForTatAgent()
    if agent_type == PrisonersDilemmaAgentType.GRUDGER:
        return GrudgerAgent()
    if agent_type == PrisonersDilemmaAgentType.RANDOM:
        return RandomAgent()
