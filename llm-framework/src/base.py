import inspect
import logging
import os
from abc import ABC, abstractmethod
from collections.abc import Mapping
from dataclasses import dataclass, field, is_dataclass
from datetime import datetime
from enum import Enum
from functools import wraps
from logging import Logger
from typing import Generic, TypeVar

from pydantic import BaseModel
from pythonjsonlogger import jsonlogger

from src.config import RunConfig

AnyGameAgent = TypeVar("AnyGameAgent", bound="Agent")
AnyGameAction = TypeVar("AnyGameAction", bound="Action")
AnyGameState = TypeVar("AnyGameState", bound="State")
AnyGameRoundState = TypeVar("AnyGameRoundState", bound="RoundState")
AnyGameConfig = TypeVar("AnyGameConfig", bound="GameConfig")
AnyGameLogger = TypeVar("AnyGameLogger", bound="GameLogger")


class EmotionName(Enum):
    NONE = "none"
    ANGER = "anger"
    DISGUST = "disgust"
    FEAR = "fear"
    HAPPINESS = "happiness"
    SADNESS = "sadness"
    SURPRISE = "surprise"


# EmotionReason is now a string to allow custom prompts from web-app
EmotionReason = str


class Emotion(BaseModel):
    name: EmotionName
    reason: str = "simple"


class NoneEmotion(Emotion):
    name: EmotionName = EmotionName.NONE
    reason: str = "simple"


class Action(BaseModel):
    pass


class Role:
    name: str


@dataclass
class RoundState(Generic[AnyGameAction]):
    round_num: int = field(default=0)

    actions: dict["Player", AnyGameAction] = field(default_factory=dict)
    inner_emotions_after_player_turn: dict["Player", Emotion | None] = field(default_factory=dict)
    outer_emotions_after_player_turn: dict["Player", Emotion | None] = field(default_factory=dict)
    inner_emotions_after_round: dict["Player", Emotion | None] = field(default_factory=dict)
    outer_emotions_after_round: dict["Player", Emotion | None] = field(default_factory=dict)


@dataclass
class State(Generic[AnyGameRoundState, AnyGameConfig]):
    game_config: AnyGameConfig
    current_round_state: AnyGameRoundState
    history: list[AnyGameRoundState] = field(default_factory=list)


class Agent(ABC, Generic[AnyGameState, AnyGameAction]):
    player: "Player"

    @abstractmethod
    def make_step(self, state: AnyGameState) -> AnyGameAction:
        pass

    def get_inner_emotion_after_player_turn(self, state: AnyGameState) -> Emotion:
        return NoneEmotion()

    def get_outer_emotion_after_player_turn(self, state: AnyGameState) -> Emotion:
        return NoneEmotion()

    def get_inner_emotion_after_round(self, state: AnyGameState) -> Emotion:
        return NoneEmotion()

    def get_outer_emotion_after_round(self, state: AnyGameState) -> Emotion:
        return NoneEmotion()


class NoneAgent(Agent, Generic[AnyGameState, AnyGameAction]):
    def make_step(self, state: AnyGameState) -> AnyGameAction:
        raise NotImplementedError("This agent should never be called")


class Player(Generic[AnyGameAgent]):
    def __init__(self, role: Role, agent: AnyGameAgent, name: str):
        self.role = role
        self.name = name
        self.agent = agent
        self.agent.player = self

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Player):
            return False
        return self.name == other.name

    def __hash__(self) -> int:
        return hash(self.name)


@dataclass
class GameConfig:
    n_rounds: int = field(default=1)
    check_emotions_after_round: bool = field(default=False)
    check_emotions_after_player_turn: bool = field(default=False)
    use_outer_emotions: bool = field(default=False)


class GameLogger(ABC, Generic[AnyGameState, AnyGameAgent, AnyGameAction]):
    def __init__(self, game_name: str, game_config: RunConfig, base_log_dir: str = "logs"):
        self.game_name = game_name
        self.game_conifg = game_config
        self.logger = self._setup_logger(game_name, base_log_dir)

    def log_before_run(self) -> None:
        self.logger.debug("Starting the game run.")

    def log_after_run(self) -> None:
        self.logger.debug("Finished the game run.")

    def log_before_run_round(self, state: AnyGameState) -> None:
        pass

    def log_after_run_round(self, state: AnyGameState) -> None:
        pass

    def log_before_game_start(self, state: AnyGameState) -> None:
        self.logger.info(
            "Game is starting.",
            extra={
                "game_name": self.game_name,
                "config": GameLogger.safe_asdict(self.game_conifg),
                "state": GameLogger.safe_asdict(state),
            },
        )

    def log_after_game_start(self, state: AnyGameState) -> None:
        self.logger.info(
            "Game started.",
            extra={"game_name": self.game_name, "state": GameLogger.safe_asdict(state)},
        )

    def log_before_game_end(self, state: AnyGameState) -> None:
        pass

    def log_after_game_end(self, state: AnyGameState) -> None:
        self.logger.info("Game has ended.", extra={"state": GameLogger.safe_asdict(state)})

    def log_before_round_start(self, state: AnyGameState) -> None:
        self.logger.info("Starting a new round.", extra={"state": GameLogger.safe_asdict(state)})

    def log_after_round_start(self, state: AnyGameState) -> None:
        pass

    def log_before_round_end(self, state: AnyGameState) -> None:
        pass

    def log_after_round_end(self, state: AnyGameState) -> None:
        self.logger.info("Round has ended.", extra={"state": GameLogger.safe_asdict(state)})

    def log_before_player_turn_start(
        self, state: AnyGameState, player: Player[AnyGameAgent]
    ) -> None:
        pass

    def log_after_player_turn_start(
        self, state: AnyGameState, player: Player[AnyGameAgent]
    ) -> None:
        pass

    def log_before_player_turn_end(
        self, state: AnyGameState, player: Player[AnyGameAgent]
    ) -> None:
        pass

    def log_after_player_turn_end(self, state: AnyGameState, player: Player[AnyGameAgent]) -> None:
        pass

    def log_before_process_player_action(
        self,
        state: AnyGameState,
        player: Player[AnyGameAgent],
        action: AnyGameAction,
    ) -> None:
        self.logger.info(
            "before_process_player_action",
            extra={"player_name": player.name, "state": GameLogger.safe_asdict(state)},
        )

    def log_after_process_player_action(
        self,
        state: AnyGameState,
        player: Player[AnyGameAgent],
        action: AnyGameAction,
    ) -> None:
        self.logger.info(
            "after_process_player_action",
            extra={"player_name": player.name, "state": GameLogger.safe_asdict(state)},
        )

    def log_before_run_player_turn(
        self, state: AnyGameState, player: Player[AnyGameAgent]
    ) -> None:
        pass

    def log_after_run_player_turn(self, state: AnyGameState, player: Player[AnyGameAgent]) -> None:
        pass

    def log_before_check_emotions_after_player_turn(
        self, state: AnyGameState, player: Player[AnyGameAgent]
    ) -> None:
        pass

    def log_after_check_emotions_after_player_turn(
        self, state: AnyGameState, player: Player[AnyGameAgent]
    ) -> None:
        pass

    def log_before_check_emotions_after_round(
        self, state: AnyGameState, player: Player[AnyGameAgent]
    ) -> None:
        pass

    def log_after_check_emotions_after_round(
        self, state: AnyGameState, player: Player[AnyGameAgent]
    ) -> None:
        pass

    def log_llm_call(self, prompt: str, model: str) -> None:
        self.logger.info("llm_call", extra={"prompt": prompt, "model": model})

    @staticmethod
    def safe_asdict(obj, visited=None):
        """
        Recursively converts a dataclass or custom object to a dictionary,
        handling nested objects and preventing infinite recursion from circular references.
        Replaces object keys with their 'name' attribute if available.

        Args:
            obj: The object to convert.
            visited (set, optional): A set of object IDs that have already been processed to prevent circular references.

        Returns:
            dict or list or str: A dictionary representation of the object, a list for iterable objects,
                                or a string for non-serializable objects.
        """

        def stringify_key(key):
            return getattr(key, "name", str(key)) if hasattr(key, "name") else str(key)

        if visited is None:
            visited = set()

        obj_id = id(obj)
        if obj_id in visited:
            return f"<Circular reference to {obj.__class__.__name__}>"
        visited.add(obj_id)

        try:
            if is_dataclass(obj):
                return {
                    field.name: GameLogger.safe_asdict(getattr(obj, field.name), visited)
                    for field in obj.__dataclass_fields__.values()
                }
            elif isinstance(obj, Mapping):
                return {
                    stringify_key(key): GameLogger.safe_asdict(value, visited)
                    for key, value in obj.items()
                }
            elif isinstance(obj, (list, tuple, set)):
                return [GameLogger.safe_asdict(item, visited) for item in obj]
            elif hasattr(obj, "__dict__"):
                return {
                    key: GameLogger.safe_asdict(value, visited)
                    for key, value in obj.__dict__.items()
                    if not key.startswith("_")
                }
            elif isinstance(obj, (str, int, float, bool, type(None))):
                return obj
            else:
                return str(obj)
        finally:
            visited.discard(obj_id)

    def _setup_logger(self, game_name: str, log_dir: str) -> Logger:
        """
        Set up the logger with a JSON file handler.

        :param game_name: Name of the game.
        :param log_dir: Base directory for logs.
        :return: Configured logger.
        """
        specific_log_dir = os.path.join(log_dir, game_name)
        os.makedirs(specific_log_dir, exist_ok=True)
        current_time = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_filename = os.path.join(specific_log_dir, f"log_{current_time}.json")

        logger = logging.getLogger(f"{game_name}GameLogger")
        logger.setLevel(logging.DEBUG)

        # Prevent adding multiple handlers if logger is already configured
        if not logger.handlers:
            file_handler = logging.FileHandler(log_filename)
            file_handler.setLevel(logging.DEBUG)

            # Create JSON formatter and add it to the handler
            json_formatter = jsonlogger.JsonFormatter("%(asctime)s %(levelname)s %(message)s")
            file_handler.setFormatter(json_formatter)

            logger.addHandler(file_handler)

        return logger


def log_game_event(func):
    @wraps(func)
    def wrapper(self, *args, **kwargs):
        event_name = func.__name__[3:] if func.__name__.startswith("on_") else func.__name__

        bound_args = inspect.signature(func).bind(self, *args, **kwargs)
        bound_args.apply_defaults()
        log_args = dict(bound_args.arguments)
        log_args.pop("self", None)  # Remove 'self' from the arguments

        # Helper function to call log methods
        def call_log(method_suffix: str) -> None:
            log_method = getattr(self.logger, f"{method_suffix}_{event_name}", None)
            if callable(log_method):
                log_method(**log_args)

        call_log("log_before")

        result = func(self, *args, **kwargs)

        call_log("log_after")

        return result

    return wrapper


class Game(ABC, Generic[AnyGameState, AnyGameAgent, AnyGameAction, AnyGameConfig, AnyGameLogger]):
    def __init__(
        self,
        config: AnyGameConfig,
        players: list[Player[AnyGameAgent]],
        logger: GameLogger[AnyGameState, AnyGameAgent, AnyGameAction],
    ):
        self.config = config
        self.players = players
        self.logger = logger

    @abstractmethod
    def initialize_state(self, players: list[Player[AnyGameAgent]]) -> AnyGameState:
        pass

    @abstractmethod
    def flush_round_state(self, state: AnyGameState, round: int) -> AnyGameState:
        pass

    @log_game_event
    def run(self):
        state = self.initialize_state(self.players)
        state = self.on_game_start(state)
        for round in range(1, self.config.n_rounds + 1):
            state = self.on_round_start(state)
            state = self.run_round(state)
            state = self.on_round_end(state)
            state = self.flush_round_state(state, round)
        self.on_game_end(state)

    @log_game_event
    def run_round(self, state: AnyGameState) -> AnyGameState:
        for player in self.players:
            state = self.on_player_turn_start(state, player)
        for player in self.players:
            state = self.run_player_turn(state, player)
            state = self.check_emotions_after_player_turn(state, player)
        for player in self.players:
            state = self.on_player_turn_end(state, player)
        for player in self.players:
            state = self.check_emotions_after_round(state, player)
        return state

    @log_game_event
    def run_player_turn(self, state: AnyGameState, player: Player[AnyGameAgent]) -> AnyGameState:
        agent = player.agent
        action = agent.make_step(state)
        state.current_round_state.actions[player] = action
        state = self.process_player_action(state, player, action)
        return state

    @log_game_event
    @abstractmethod
    def process_player_action(
        self,
        state: AnyGameState,
        player: Player[AnyGameAgent],
        action: AnyGameAction,
    ) -> AnyGameState:
        pass

    @log_game_event
    def on_game_start(self, state: AnyGameState) -> AnyGameState:
        return state

    @log_game_event
    def on_game_end(self, state: AnyGameState) -> None:
        pass

    @log_game_event
    def on_round_start(self, state: AnyGameState) -> AnyGameState:
        return state

    @log_game_event
    def on_round_end(self, state: AnyGameState) -> AnyGameState:
        return state

    @log_game_event
    def on_player_turn_start(
        self, state: AnyGameState, player: Player[AnyGameAgent]
    ) -> AnyGameState:
        return state

    @log_game_event
    def on_player_turn_end(
        self, state: AnyGameState, player: Player[AnyGameAgent]
    ) -> AnyGameState:
        return state

    @log_game_event
    def check_emotions_after_player_turn(
        self, state: AnyGameState, player: Player[AnyGameAgent]
    ) -> AnyGameState:
        agent = player.agent

        inner_emotion = agent.get_inner_emotion_after_player_turn(state)
        state.current_round_state.inner_emotions_after_player_turn[player] = inner_emotion

        outer_emotion = agent.get_outer_emotion_after_player_turn(state)
        state.current_round_state.inner_emotions_after_player_turn[player] = outer_emotion

        return state

    @log_game_event
    def check_emotions_after_round(
        self, state: AnyGameState, player: Player[AnyGameAgent]
    ) -> AnyGameState:
        agent = player.agent

        inner_emotion = agent.get_inner_emotion_after_round(state)
        state.current_round_state.inner_emotions_after_round[player] = inner_emotion

        outer_emotion = agent.get_outer_emotion_after_round(state)
        state.current_round_state.outer_emotions_after_round[player] = outer_emotion

        return state
