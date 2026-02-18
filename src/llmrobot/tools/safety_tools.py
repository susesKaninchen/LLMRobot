from __future__ import annotations

from llmrobot.robot.ws_client import RobotWebSocketClient


class SafetyTools:
    def __init__(self, ws_client: RobotWebSocketClient) -> None:
        self.ws_client = ws_client

    async def stop_all_motors(self) -> str:
        for name in ("motorA", "motorB", "motorC", "motorD"):
            await self.ws_client.send_json({name: "stop"})
        return "ok"

    async def neutral_drive(self) -> str:
        await self.ws_client.send_json({"x": 0.0, "y": 0.0})
        return "ok"

    async def emergency_stop(self, reason: str) -> str:
        await self.neutral_drive()
        await self.stop_all_motors()
        return f"emergency_stop:{reason}"
