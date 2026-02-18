from __future__ import annotations

import asyncio
import json
import logging
from typing import Any

import websockets
from websockets.exceptions import ConnectionClosed

from llmrobot.robot.state_store import StateStore

logger = logging.getLogger(__name__)


class RobotWebSocketClient:
    def __init__(self, ws_url: str, state_store: StateStore) -> None:
        self.ws_url = ws_url
        self.state_store = state_store
        self._ws: websockets.ClientConnection | None = None
        self._send_lock = asyncio.Lock()

    @property
    def connected(self) -> bool:
        return self._ws is not None

    async def connect(self) -> None:
        if self._ws is None:
            self._ws = await websockets.connect(self.ws_url)
            logger.info("Connected websocket: %s", self.ws_url)

    async def close(self) -> None:
        if self._ws is not None:
            await self._ws.close()
            self._ws = None

    async def send_json(self, payload: dict[str, Any]) -> None:
        if self._ws is None:
            raise RuntimeError("websocket not connected")
        async with self._send_lock:
            await self._ws.send(json.dumps(payload))

    async def listen_forever(self) -> None:
        while True:
            try:
                await self.connect()
                assert self._ws is not None
                async for message in self._ws:
                    self._handle_message(message)
            except (OSError, ConnectionClosed) as exc:
                logger.warning("Websocket disconnected: %s", exc)
                self._ws = None
                await asyncio.sleep(1.0)

    def _handle_message(self, message: str) -> None:
        try:
            payload = json.loads(message)
        except json.JSONDecodeError:
            logger.debug("Ignoring non-json message: %r", message)
            return

        if isinstance(payload, dict):
            self.state_store.update(payload)
