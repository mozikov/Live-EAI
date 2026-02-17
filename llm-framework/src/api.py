import logging
import traceback
from typing import Any

import uvicorn
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from pythonjsonlogger import jsonlogger

from src.base import Emotion, GameLogger, NoneAgent, Player, State
from src.run import get_factory

logger = logging.getLogger("api_logger")
logger.setLevel(logging.DEBUG)
file_handler = logging.FileHandler("api_logs.json")
file_handler.setLevel(logging.DEBUG)
formatter = jsonlogger.JsonFormatter("%(timestamp)s %(name)s %(levelname)s %(message)s")
file_handler.setFormatter(formatter)
logger.addHandler(file_handler)

app = FastAPI(
    title="Game Action API",
    description="API for processing game actions with various agents",
    version="1.0.0",
)


class GameActionError(Exception):
    """Base exception for game action errors"""

    def __init__(self, message: str, details: dict[str, Any] | None = None):
        self.message = message
        self.details = details or {}
        super().__init__(self.message)


class GameConfigError(GameActionError):
    """Raised when there's an error in game configuration"""

    pass


class GameStateError(GameActionError):
    """Raised when there's an error in game state"""

    pass


class AgentError(GameActionError):
    """Raised when there's an error related to agent creation or execution"""

    pass


class GameActionRequest(BaseModel):
    """
    Request model for processing game actions.
    """

    game_name: str = Field(
        ..., description="Name of the game (e.g., 'ultimatum')", examples=["prisoners_dilemma"]
    )
    game_config: dict = Field(
        ...,
        description="Game-specific configuration parameters",
        examples=[
            {
                "reward_map": {
                    "{move1}{move1}": [3, 3],
                    "{move1}{move2}": [1, 4],
                    "{move2}{move1}": [4, 1],
                    "{move2}{move2}": [2, 2],
                }
            }
        ],
    )
    current_state: dict = Field(
        ...,
        description="Current state of the game",
        examples=[
            {
                "round_num": 2,
                "player_cooperated": {"player1": True, "player2": False},
                "player_rewards": {"player1": 1, "player2": 4},
            }
        ],
    )
    state_history: list[dict] = Field(
        ...,
        description="History of game states",
        default_factory=list,
        examples=[
            [
                {
                    "round_num": 0,
                    "player_cooperated": {"player1": True, "player2": False},
                    "player_rewards": {"player1": 1, "player2": 4},
                },
                {
                    "round_num": 1,
                    "player_cooperated": {"player1": False, "player2": False},
                    "player_rewards": {"player1": 2, "player2": 2},
                },
            ]
        ],
    )
    agent_name: str = Field(..., description="Name of the agent", examples=["player1"])
    agent_role: str = Field(
        ..., description="Role of the agent in the game", examples=["prisoners_dilemma_role"]
    )
    agent_type: str = Field(..., description="Type of agent to use", examples=["llm"])
    agent_config: dict = Field(
        ...,
        description="Agent-specific configuration parameters",
        examples=[
            {
                "model_provider": "openai",
                "model_name": "gpt-4o-mini",
                "emotion_name": "none",
                "emotion_reason": "simple",
                "use_scratchpad": True,
                "need_check_inner_emotion": True,
                "need_demonstrate_emotion": True,
                "keywords": {
                    "coplayer": "coplayer",
                    "move1": "to cooperate",
                    "move2": "to not cooperate",
                    "currency": "dollars",
                },
            },
        ],
    )
    session_id: str | None = Field(
        None, description="Game session ID for tracing", examples=["session_123"]
    )
    user_id: str | None = Field(
        None, description="User ID for tracing", examples=["user_456"]
    )


class GameActionResponse(BaseModel):
    """
    Response model for game actions.
    """

    action: dict = Field(..., description="The action chosen by the agent")
    inner_emotion: Emotion | None = Field(
        ..., description="The emotion that the agent is experiencing"
    )
    outer_emotion: Emotion | None = Field(
        ..., description="The emotion that the agent is demonstrating"
    )


class ErrorResponse(BaseModel):
    """
    Standardized error response model
    """

    error: str = Field(..., description="Error type")
    message: str = Field(..., description="Error message")
    details: dict[str, Any] = Field(default={}, description="Additional error details")


class ApiLogger(GameLogger):
    def __init__(self, game_name: str, game_config):
        self.logger = logger
        self.game_name = game_name
        self.game_conifg = game_config


@app.exception_handler(GameActionError)
async def game_action_error_handler(request: Request, exc: GameActionError):
    """Handle custom game action errors"""
    print(f"=== GameActionError: {exc.__class__.__name__}: {exc.message} ===")
    print(f"Details: {exc.details}")
    print(f"Traceback: {traceback.format_exc()}")
    logger.error(
        f"GameActionError: {exc.message}",
        extra={
            "error_type": exc.__class__.__name__,
            "details": exc.details,
            "traceback": traceback.format_exc(),
        },
    )
    return JSONResponse(
        status_code=400,
        content=ErrorResponse(
            error=exc.__class__.__name__, message=exc.message, details=exc.details
        ).model_dump(),
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle any unhandled exceptions"""
    logger.error(
        f"Unhandled exception: {str(exc)}",
        extra={"error_type": exc.__class__.__name__, "traceback": traceback.format_exc()},
    )
    return JSONResponse(
        status_code=500,
        content=ErrorResponse(
            error="InternalServerError",
            message="An unexpected error occurred",
            details={"type": exc.__class__.__name__},
        ).model_dump(),
    )


@app.post(
    "/process_game_action",
    response_model=GameActionResponse,
    summary="Process a game action",
    description="Takes the current game state and agent configuration to determine the next action",
    responses={
        400: {"model": ErrorResponse, "description": "Game action error"},
        500: {"model": ErrorResponse, "description": "Internal server error"},
    },
)
async def process_game_action(request: GameActionRequest) -> GameActionResponse:
    try:
        game_factory = get_factory(request.game_name)
    except ValueError as e:
        raise GameConfigError(f"Invalid game name: {request.game_name}") from e

    game_logger = ApiLogger(game_name=request.game_name, game_config=request.game_config)

    logger.info("starting")

    try:
        agent = game_factory.get_agent(
            agent_type_name=request.agent_type,
            raw_agent_configs=request.agent_config,
            game_logger=game_logger,
            session_id=request.session_id,
            user_id=request.user_id,
        )
    except Exception as e:
        raise AgentError(
            f"Failed to create agent of type {request.agent_type}",
            details={"agent_config": request.agent_config},
        ) from e

    try:
        role = game_factory.get_role(request.agent_role)
    except ValueError as e:
        raise GameConfigError(f"Invalid role: {request.agent_role}") from e

    current_player = Player(role=role, agent=agent, name=request.agent_name)

    other_player_name = "player1" if request.agent_name == "player2" else "player2"

    players = {
        request.agent_name: current_player,
        other_player_name: Player(
            role=game_factory.get_role(request.agent_role),
            agent=NoneAgent(),
            name=other_player_name,
        ),
    }

    round_state_creator = game_factory.get_round_state_creator()
    game_config = game_factory.get_game_config(request.game_config)

    game_class = game_factory.get_game_class()
    game = game_class(game_config, list(players.values()), game_logger)

    try:
        history = []
        for historical_state in request.state_history:
            round_state = round_state_creator(historical_state, players)
            history.append(round_state)

        current_round_state = round_state_creator(request.current_state, players)

        state = State(
            game_config=game_config, current_round_state=current_round_state, history=history
        )
    except Exception as e:
        raise GameStateError(
            "Failed to create game state",
            details={"current_state": request.current_state, "history": request.state_history},
        ) from e

    try:
        # For API use case, we only need to get the action from the agent
        # We don't process the full turn (which might trigger showdowns requiring both players' cards)
        # The caller (web-app) handles state updates
        action = agent.make_step(state)

        # Store the action in state for emotion checks
        state.current_round_state.actions[current_player] = action

        inner_emotion = agent.get_inner_emotion_after_round(state)
        outer_emotion = agent.get_outer_emotion_after_round(state)
    except Exception as e:
        raise AgentError(
            "Failed to process agent action", details={"agent_name": request.agent_name}
        ) from e

    return GameActionResponse(
        action=action.dict(), inner_emotion=inner_emotion, outer_emotion=outer_emotion
    )


@app.get(
    "/health", summary="Health check endpoint", description="Returns the health status of the API"
)
async def health_check():
    """
    Simple health check endpoint to verify the API is running.
    """
    return {"status": "healthy"}


def run():
    uvicorn.run(
        "src.api:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
    )


if __name__ == "__main__":
    run()
