from __future__ import annotations

from dataclasses import dataclass


@dataclass
class SafetyCheckResult:
    ok: bool
    reason: str = ""


class SafetyAgent:
    def __init__(self, low_battery_threshold: float, max_status_age_s: float) -> None:
        self.low_battery_threshold = low_battery_threshold
        self.max_status_age_s = max_status_age_s

    def evaluate(self, latest_status: dict, status_age_s: float) -> SafetyCheckResult:
        if status_age_s > self.max_status_age_s:
            return SafetyCheckResult(False, "status_stale")

        battery_voltage = latest_status.get("batteryVoltage")
        if isinstance(battery_voltage, (int, float)) and battery_voltage < self.low_battery_threshold:
            return SafetyCheckResult(False, "low_battery")

        return SafetyCheckResult(True)
