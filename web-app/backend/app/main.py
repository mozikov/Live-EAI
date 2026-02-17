from collections import defaultdict
from typing import Any

from fastapi import FastAPI, Request, status
from fastapi.encoders import jsonable_encoder
from fastapi.openapi.utils import get_openapi
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import ValidationError
from starlette.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.infrastructure.config import settings
from app.infrastructure.logging_config import logger
from app.middleware.localization_middleware import LocalizationMiddleware
from app.router.main import api_router
from app.services.translation_manager import TranslationManager
from app.infrastructure.minio_client import ensure_bucket


@asynccontextmanager
async def lifespan(app: FastAPI):
    ensure_bucket()
    yield


app = FastAPI(lifespan=lifespan,
              docs_url="/api/docs",
              openapi_url="/api/openapi.json")
app.mount("/static", StaticFiles(directory="app/static"), name="static")

app.add_middleware(LocalizationMiddleware)


def custom_openapi():  # type: ignore
    if app.openapi_schema:
        return app.openapi_schema

    openapi_schema = get_openapi(
        title="Game API",
        version="1.0.0",
        routes=app.routes,
    )

    openapi_schema["paths"]["/games/play/{session_token}"] = {
        "get": {
            "summary": "Connect to a game session via WebSocket",
            "description": (
                "### WebSocket Messages:\n"
                "- **handshake**: Requests the player to send their ID for identification.\n"
                "- **wait_players**: Waiting for another player to connect.\n"
                "- **wait**: Indicates that the game is waiting for all players to make their moves.\n"
                "- **emotion**: Sends the emotion of the player. The message format is:\n"
                "  ```json\n"
                "  {\n"
                '    "type": "emotion",\n'
                '    "content": {"type": emotion_type, "content": file_url}\n'
                "  }\n"
                "  ```\n"
                "- **avatar**: Sends the avatar of the player. The message format is:\n"
                "  ```json\n"
                "  {\n"
                '    "type": "avatar",\n'
                '    "content": "avatar_type"\n'
                "  }\n"
                "  ```\n"
                "- **move**: Prompt for the player to make a move. The message format is:\n"
                "  ```json\n"
                "  {\n"
                '    "type": "move",\n'
                '    "content": {\n'
                "      \"user_position\": \"player_a\",  // Indicates whether the player is 'player_a' or 'player_b'\n"
                '      "current_round_number": 9      // The current round number\n'
                '      "is_play_with_ai": true      // Indicates whether the player is playing with an AI\n'
                '      "opponent_type": "any"      // Type of opponent (ai, human, any)\n'
                '      "need_imitate_human": false      // Whether to imitate human (true, false)\n'
                "    }\n"
                "  }\n"
                "  ```\n"
                "- **results**: Sends the results of the current round and game history to the players. The message format is:\n"
                "  ```json\n"
                "  {\n"
                '    "type": "results",\n'
                '    "content": {\n'
                '      "round_results": {\n'
                '        "round_number": 1,\n'
                '        "playerA_strategy": "Cooperate",\n'
                '        "playerB_strategy": "Cooperate",\n'
                '        "playerA_payoff": 3,\n'
                '        "playerB_payoff": 3,\n'
                '        "playerA_emotion": null,\n'
                '        "playerB_emotion": null,\n'
                '        "playerA_decision_scratchpad": null,\n'
                '        "playerB_decision_scratchpad": null,\n'
                '        "avatar_url": "http://airi.net/static/avatars/bot/neutral.mp4"\n'
                "      },\n"
                '      "game_history": [\n'
                "        {\n"
                '          "round_number": 1,\n'
                '          "playerA_strategy": "Cooperate",\n'
                '          "playerB_strategy": "Cooperate",\n'
                '          "playerA_payoff": 3,\n'
                '          "playerB_payoff": 3,\n'
                '          "playerA_emotion": null,\n'
                '          "playerB_emotion": null,\n'
                '          "playerA_decision_scratchpad": null,\n'
                '          "playerB_decision_scratchpad": null\n'
                "        }\n"
                "      ]\n"
                "    }\n"
                "  }\n"
                "  ```\n"
                "- **game_over**: Indicates that the game has ended.\n"
                "- **disconnected**: Indicates that the second player is disconnected.\n"
                "- **error**: Indicates that an error has occurred during the game.\n"
            ),
            "parameters": [
                {
                    "name": "session_token",
                    "in": "path",
                    "required": True,
                    "description": "A unique token for identifying the game session.",
                    "schema": {
                        "type": "string",
                    },
                }
            ],
            "responses": {
                "101": {
                    "description": "Switching Protocols - The client is switching protocols as requested by the server."
                },
                "400": {
                    "description": "Bad Request - Invalid session token or WebSocket connection issue."
                },
                "500": {
                    "description": "Internal Server Error - Unexpected error during the game session."
                },
            },
        }
    }

    app.openapi_schema = openapi_schema
    return app.openapi_schema


app.openapi = custom_openapi  # type: ignore


@app.exception_handler(ValidationError)
async def validation_exc_handler(
    request: Request,  # noqa: ARG001
    exc: ValidationError,
) -> JSONResponse:
    for pydantic_error in exc.errors():
        reformatted_message = defaultdict(list)
        loc, msg = pydantic_error["loc"], pydantic_error["msg"]
        filtered_loc = loc[1:] if loc[0] in ("body", "query", "path") else loc
        field_string = ".".join(map(str, filtered_loc))
        reformatted_message[field_string].append(msg)

    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=jsonable_encoder(
            {"detail": "Invalid request", "errors": reformatted_message}
        ),
    )


@app.exception_handler(RuntimeError)
async def runtime_error_handler(
    _: Request,
    exc: RuntimeError,  # noqa: ARG001
) -> JSONResponse:
    logger.error(f"RuntimeError occurred: {exc}")

    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"detail": "Invalid request", "error": str(exc)},
    )


@app.get("/api/test")
def test() -> Any:
    tm = TranslationManager()
    logger.info("test info logs")
    logger.error("test error logs")
    return {"message": tm._("Hello, world!")}


# Set all CORS enabled origins
if settings.BACKEND_CORS_ORIGINS:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[
            str(origin).strip("/") for origin in settings.BACKEND_CORS_ORIGINS
        ],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

app.include_router(api_router)
