import uuid

from app.enums.games_enum import GamesEnum
from app.infrastructure.config import settings

from .agent import AgentServiceAbstract


class AgentOpenaiService(AgentServiceAbstract):
    llm_url: str = settings.AGENT_OPENAI_URL
    email: str = "openai@agent.dev"
    agent_name: str = "player2"
    model_name: str = settings.LLM_MODEL_NAME
    model_provider: str = settings.LLM_MODEL_PROVIDER

    def init(self) -> None:
        if self.game_manager is None:
            raise RuntimeError("Game manager not set")

        if self.game_service is None:
            raise RuntimeError("Game service not set")

        self.game_service.set_model_name(self.model_name)
        self.game_service.set_model_provider(self.model_provider)
        self.game_service.set_check_emotions(self.game_manager.get_check_emotions())
        self.game_service.set_demonstrate_emotions(
            self.game_manager.get_demonstrate_emotions()
        )
        self.game_service.set_reward_map(self.game_manager.get_strategies())
        self.game_service.set_emotion_name(self.game_manager.get_emotion_name())
        self.game_service.set_emotion_reason(self.game_manager.get_emotion_reason())
        self.game_service.set_use_scratchpad(self.game_manager.get_check_emotions())

        match self.game_manager.get_game_name():
            case GamesEnum.BOS.value:
                self.game_service.set_n_rounds(self.game_manager.get_max_rounds())  # type: ignore

    def get_id(self) -> uuid.UUID:
        if not self.agent_user:
            raise RuntimeError("agent user not initialized")

        return self.agent_user.id
