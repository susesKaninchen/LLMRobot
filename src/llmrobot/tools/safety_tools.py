from __future__ import annotations

from llmrobot.robot.ws_client import RobotWebSocketClient


class SafetyTools:
    def __init__(self, ws_client: RobotWebSocketClient) -> None:
        self.ws_client = ws_client

    def stop_all_motors(self) -> str:
        """Stop all motors; if WS is not connected, return a non-fatal status string."""
        for name in ("motorA", "motorB", "motorC", "motorD"):
            try:
                self.ws_client.send_json({name: "stop"})
            except RuntimeError:
                return "skipped:not_connected"
        return "ok"

    def neutral_drive(self) -> str:
        """Send neutral drive command; if WS is not connected, return a non-fatal status string."""
        try:
            self.ws_client.send_json({"x": 0.0, "y": 0.0})
        except RuntimeError:
            return "skipped:not_connected"
        return "ok"

    def emergency_stop(self, reason: str) -> str:
        """Attempt emergency stop without crashing when the WS is not connected yet."""
        neutral_result = self.neutral_drive()
        motors_result = self.stop_all_motors()
        if neutral_result == "skipped:not_connected" or motors_result == "skipped:not_connected":
            return f"emergency_stop_skipped:{reason}:not_connected"
        return f"emergency_stop:{reason}"
