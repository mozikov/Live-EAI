from enum import Enum

from src.base import Emotion, EmotionName, GameLogger
from src.config import LLMAgentConfigs
from src.llm.models import LLM
from src.llm.prompt_runner import prompt_runner_factory

from .llm import BattleOfSexesLLMAgent
from .simple import (
    AlternatingAgent,
    AlwaysActivity1Agent,
    AlwaysActivity2Agent,
    MajorityAgent,
    RandomAgent,
    TitForTatAgent,
)


class BattleOfSexesAgentType(str, Enum):
    LLM = "llm"
    ALWAYS_ACTIVITY1 = "always_activity1"
    ALWAYS_ACTIVITY2 = "always_activity2"
    RANDOM = "random"
    ALTERNATING = "alternating"
    TIT_FOR_TAT = "tit_for_tat"
    MAJORITY = "majority"


def agent_factory(
    agent_type: BattleOfSexesAgentType,
    raw_agent_configs: dict,
    game_logger: GameLogger,
    session_id: str | None = None,
    user_id: str | None = None,
    game_name: str | None = None,
):
    """Create appropriate agent based on type"""
    if agent_type == BattleOfSexesAgentType.LLM:
        agent_configs = LLMAgentConfigs(**raw_agent_configs)
        llm = LLM(model_provider=agent_configs.model_provider, model_name=agent_configs.model_name)
        prompt_runner = prompt_runner_factory(llm, session_id, user_id, game_name)
        emotion = Emotion(
            name=EmotionName(agent_configs.emotion_name),
            reason=agent_configs.emotion_reason,
        )
        return BattleOfSexesLLMAgent(
            configs=agent_configs,
            prompt_runner=prompt_runner,
            emotion=emotion,
            game_logger=game_logger,
        )
    if agent_type == BattleOfSexesAgentType.ALWAYS_ACTIVITY1:
        return AlwaysActivity1Agent()
    if agent_type == BattleOfSexesAgentType.ALWAYS_ACTIVITY2:
        return AlwaysActivity2Agent()
    if agent_type == BattleOfSexesAgentType.RANDOM:
        return RandomAgent()
    if agent_type == BattleOfSexesAgentType.ALTERNATING:
        return AlternatingAgent()
    if agent_type == BattleOfSexesAgentType.TIT_FOR_TAT:
        return TitForTatAgent()
    if agent_type == BattleOfSexesAgentType.MAJORITY:
        return MajorityAgent()
