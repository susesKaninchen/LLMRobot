from __future__ import annotations

from llmrobot.robot.ws_client import RobotWebSocketClient


class SafetyTools:
    def __init__(self, ws_client: RobotWebSocketClient) -> None:
        self.ws_client = ws_client

    def stop_all_motors(self) -> str:
        for name in ("motorA", "motorB", "motorC", "motorD"):
            self.ws_client.send_json({name: "stop"})
        return "ok"

    def neutral_drive(self) -> str:
        self.ws_client.send_json({"x": 0.0, "y": 0.0})
        return "ok"

    def emergency_stop(self, reason: str) -> str:
        self.neutral_drive()
        self.stop_all_motors()
        return f"emergency_stop:{reason}"
