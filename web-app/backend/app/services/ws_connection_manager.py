import asyncio
from collections.abc import AsyncGenerator
from typing import Any

from fastapi import WebSocket
from starlette.websockets import WebSocketState

from app.infrastructure.config import settings
from app.infrastructure.logging_config import logger


class WsConnectionManager:
    logs_stdout: dict[str, list[str]] = {}

    def __init__(self) -> None:
        self.active_connections: dict[str, list[WebSocket]] = {}

    def get_active_connections(self) -> dict[str, list[str]]:
        connections = {}
        for k, v in self.active_connections.items():
            connections[f"game_ws_id_{k}"] = [
                f"{x.user_email} connected"  # type: ignore
                for x in v
            ]
        return connections

    def get_logs_stdout(self) -> dict[Any, Any]:
        return self.logs_stdout

    def append_logs_stdout(
        self,
        game_ws_id: str,
        user_email: str,
        log_msg: str,
    ) -> None:
        """Add logs to stdout

        Args:
            game_ws_id (str): game websocket id
            log_msg (str): log message
        """
        if len(self.logs_stdout) > 1024:
            self.logs_stdout = {}

        if f"game_ws_id_{game_ws_id}" not in self.logs_stdout:
            self.logs_stdout[f"game_ws_id_{game_ws_id}"] = {}  # type: ignore

        if user_email not in self.logs_stdout[f"game_ws_id_{game_ws_id}"]:
            self.logs_stdout[f"game_ws_id_{game_ws_id}"][user_email] = []  # type: ignore

        self.logs_stdout[f"game_ws_id_{game_ws_id}"][user_email].append(log_msg)  # type: ignore

    async def connect(
        self,
        game_ws_id: str,
        websocket: WebSocket,
    ) -> None:
        """
        Accepts a WebSocket connection and adds it to the list
        of active connections for the specified game.

        :param game_ws_id: The game_ws_id of the game.
        :param websocket: The WebSocket connection to accept.
        """
        logger.info(f"Connection established {game_ws_id=}")
        await websocket.accept()
        if game_ws_id not in self.active_connections:
            self.active_connections[game_ws_id] = []
        self.active_connections[game_ws_id].append(websocket)

    def disconnect(
        self,
        game_ws_id: str,
        websocket: WebSocket,
    ) -> None:
        """
        Removes a WebSocket connection from the list of active connections for the specified game.

        :param game_ws_id: The game_ws_id of the game.
        :param websocket: The WebSocket connection to remove.
        """
        if game_ws_id in self.active_connections:
            if websocket in self.active_connections[game_ws_id]:
                self.active_connections[game_ws_id].remove(websocket)
            if not self.active_connections[game_ws_id]:
                self.active_connections.pop(game_ws_id, None)

    async def send_personal_message(
        self,
        message: dict[str, Any],
        websocket: WebSocket,
    ) -> None:
        """
        Sends a personal message to a specific WebSocket connection.

        :param message: The message to send.
        :param websocket: The WebSocket connection to send the message to.
        """
        if (
            websocket.client_state == WebSocketState.CONNECTED
            and websocket.application_state == WebSocketState.CONNECTED
        ):
            await websocket.send_json(message)

    async def broadcast(
        self,
        game_ws_id: str,
        message: dict[str, Any],
    ) -> None:
        """
        Sends a message to all active WebSocket connections for a specific game.

        :param game_ws_id: The game_ws_id of the game.
        :param message: The message to broadcast.
        """

        if game_ws_id in self.active_connections:
            async for websocket in self.iter_over_connections(game_ws_id=game_ws_id):
                try:
                    if (
                        websocket.client_state == WebSocketState.CONNECTED
                        and websocket.application_state == WebSocketState.CONNECTED
                    ):
                        await websocket.send_json(message)
                except Exception as e:
                    logger.error(f"Error send json message: {e}")

    def count_connections(self, game_ws_id: str) -> int:
        return len(self.active_connections.get(game_ws_id, []))

    async def wait_for_connections(
        self,
        game_ws_id: str,
        websocket: WebSocket,
        timeout: int = settings.PLAYER_WAIT_TIMEOUT,
    ) -> None:
        """
        Waits for at least two WebSocket connections to be active  for a specific game.
        If fewer than two connections exist, it sends a wait message to the provided WebSocket.

        :param game_ws_id: The game_ws_id of the game.
        :param websocket: The WebSocket to notify if waiting.
        :param timeout: The maximum time to wait for the second connection.
        """
        logger.info(
            f"wait for connections for game_ws_id {game_ws_id} with timeout: {timeout}"
        )
        if self.count_connections(game_ws_id) < 2:
            await asyncio.wait_for(
                self._wait_for_second_connection(game_ws_id), timeout=timeout
            )

    async def _wait_for_second_connection(
        self,
        game_ws_id: str,
    ) -> None:
        while self.count_connections(game_ws_id) < 2:
            await asyncio.sleep(0.5)

    async def iter_over_connections(
        self,
        game_ws_id: str,
    ) -> AsyncGenerator[Any, Any]:
        """Iterate over connections.

        Args:
            game_ws_id (str): game websocket id
        """
        for ws in self.active_connections[game_ws_id]:
            yield ws

    async def close_all_connections(
        self,
        game_ws_id: str,
    ) -> None:
        """
        Closes all WebSocket connections for a specific game.

        :param game_ws_id: The game_ws_id of the game.
        """
        if game_ws_id in self.active_connections:
            async for websocket in self.iter_over_connections(game_ws_id=game_ws_id):
                try:
                    if (
                        websocket.client_state == WebSocketState.CONNECTED
                        or websocket.application_state == WebSocketState.CONNECTED
                    ):
                        logger.info(f"Websocket is closed for {game_ws_id=}")
                        await websocket.close()
                except Exception as e:
                    logger.error(f"Error closing websocket: {e}")
            self.active_connections.pop(game_ws_id, None)


ws_conn_manager = WsConnectionManager()
