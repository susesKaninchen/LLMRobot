from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any


@dataclass
class StateStore:
    latest_status: dict[str, Any] = field(default_factory=dict)
    updated_at: float = 0.0

    def update(self, payload: dict[str, Any]) -> None:
        self.latest_status = payload
        self.updated_at = time.time()

    def get_latest(self) -> dict[str, Any]:
        return self.latest_status

    def age_seconds(self) -> float:
        if self.updated_at <= 0:
            return float("inf")
        return max(0.0, time.time() - self.updated_at)
