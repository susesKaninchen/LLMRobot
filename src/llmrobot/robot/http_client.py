from __future__ import annotations

from typing import Any

import httpx


class RobotHttpClient:
    def __init__(self, base_url: str, timeout_s: float = 5.0) -> None:
        self._client = httpx.Client(base_url=base_url, timeout=timeout_s)

    def close(self) -> None:
        self._client.close()

    def get_config(self) -> dict[str, Any]:
        response = self._client.get("/getConfig")
        response.raise_for_status()
        return response.json()

    def get_bindings(self) -> list[dict[str, Any]]:
        response = self._client.get("/getBindings")
        response.raise_for_status()
        return response.json()

    def set_bindings(self, bindings: list[dict[str, Any]]) -> None:
        response = self._client.post("/control_bindings", json=bindings)
        response.raise_for_status()

    def update_config(self, form_fields: dict[str, Any]) -> None:
        response = self._client.post("/config", data=form_fields)
        response.raise_for_status()

    def reboot(self) -> None:
        response = self._client.get("/reboot")
        response.raise_for_status()

    def reset_config(self) -> None:
        response = self._client.get("/resetconfig")
        response.raise_for_status()

    def wifi_disable(self) -> dict[str, Any]:
        response = self._client.post("/wifi/disable")
        response.raise_for_status()
        return response.json()
