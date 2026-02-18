from __future__ import annotations

import time
from dataclasses import dataclass, field
from threading import Lock
from typing import Any


@dataclass
class StateStore:
    latest_status: dict[str, Any] = field(default_factory=dict)
    updated_at: float = 0.0
    _lock: Lock = field(default_factory=Lock, init=False, repr=False)

    def update(self, payload: dict[str, Any]) -> None:
        with self._lock:
            self.latest_status = payload
            self.updated_at = time.time()

    def get_latest(self) -> dict[str, Any]:
        with self._lock:
            return dict(self.latest_status)

    def age_seconds(self) -> float:
        with self._lock:
            if self.updated_at <= 0:
                return float("inf")
            return max(0.0, time.time() - self.updated_at)
