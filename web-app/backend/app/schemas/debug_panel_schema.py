from datetime import datetime
from typing import Any
from uuid import UUID

from app.schemas.base_schema import BaseSchema


class DebugPanelSchema(BaseSchema):
    name: str
    game_ws_id: str
    player_a_id: UUID
    player_a_email: str
    player_b_id: UUID
    player_b_email: str
    start_time: datetime | None
    end_time: datetime | None
    rounds: list[dict[Any, Any]]


class DebugSocketConnections(BaseSchema):
    active_connections: dict[Any, Any]
    logs_stdout: dict[Any, Any]
