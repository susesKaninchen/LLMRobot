from __future__ import annotations

import json
import logging
import threading
import time
from typing import Any

from websockets.exceptions import ConnectionClosed, WebSocketException
from websockets.sync.client import ClientConnection, connect

from llmrobot.robot.state_store import StateStore

logger = logging.getLogger(__name__)


class RobotWebSocketClient:
    def __init__(self, ws_url: str, state_store: StateStore) -> None:
        self.ws_url = ws_url
        self.state_store = state_store
        self._ws: ClientConnection | None = None
        self._conn_lock = threading.Lock()
        self._stop_event = threading.Event()
        self._listener_thread: threading.Thread | None = None

    @property
    def connected(self) -> bool:
        with self._conn_lock:
            return self._ws is not None

    def start(self) -> None:
        if self._listener_thread is not None and self._listener_thread.is_alive():
            return
        self._stop_event.clear()
        self._listener_thread = threading.Thread(target=self._listen_forever, daemon=True)
        self._listener_thread.start()

    def stop(self) -> None:
        self._stop_event.set()
        with self._conn_lock:
            ws = self._ws
            self._ws = None
        if ws is not None:
            try:
                ws.close()
            except WebSocketException:
                pass
        if self._listener_thread is not None:
            self._listener_thread.join(timeout=2.0)

    def send_json(self, payload: dict[str, Any]) -> None:
        with self._conn_lock:
            ws = self._ws
        if ws is None:
            raise RuntimeError("websocket not connected")
        ws.send(json.dumps(payload))

    def _listen_forever(self) -> None:
        while not self._stop_event.is_set():
            try:
                with connect(self.ws_url, open_timeout=3, close_timeout=1) as ws:
                    with self._conn_lock:
                        self._ws = ws
                    logger.info("Connected websocket: %s", self.ws_url)
                    while not self._stop_event.is_set():
                        try:
                            message = ws.recv(timeout=1.0)
                        except TimeoutError:
                            # Idle timeout is expected when no telemetry arrives.
                            # Keep the socket open instead of reconnecting.
                            continue
                        self._handle_message(message)
            except (OSError, ConnectionClosed, WebSocketException) as exc:
                logger.warning("Websocket disconnected: %s", exc)
                time.sleep(1.0)
            finally:
                with self._conn_lock:
                    self._ws = None

    def _handle_message(self, message: str) -> None:
        try:
            payload = json.loads(message)
        except json.JSONDecodeError:
            logger.debug("Ignoring non-json message: %r", message)
            return

        if isinstance(payload, dict):
            self.state_store.update(payload)
