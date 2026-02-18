from __future__ import annotations

from typing import Any

from llmrobot.robot.http_client import RobotHttpClient
from llmrobot.robot.state_store import StateStore


class RobotConfigTools:
    def __init__(self, http_client: RobotHttpClient, state_store: StateStore) -> None:
        self.http_client = http_client
        self.state_store = state_store

    def get_config(self) -> dict[str, Any]:
        return self.http_client.get_config()

    def update_config(self, form_fields: dict[str, Any]) -> str:
        self.http_client.update_config(form_fields)
        return "ok"

    def get_bindings(self) -> list[dict[str, Any]]:
        return self.http_client.get_bindings()

    def set_bindings(self, bindings: list[dict[str, Any]]) -> str:
        self.http_client.set_bindings(bindings)
        return "ok"

    def reboot(self) -> str:
        self.http_client.reboot()
        return "ok"

    def reset_config(self) -> str:
        self.http_client.reset_config()
        return "ok"

    def wifi_disable(self) -> dict[str, Any]:
        return self.http_client.wifi_disable()

    def get_latest_status(self) -> dict[str, Any]:
        return self.state_store.get_latest()
