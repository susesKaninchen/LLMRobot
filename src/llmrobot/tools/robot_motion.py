from __future__ import annotations

from llmrobot.robot.ws_client import RobotWebSocketClient


class RobotMotionTools:
    def __init__(self, ws_client: RobotWebSocketClient) -> None:
        self.ws_client = ws_client

    async def drive_xy(self, x: float, y: float) -> str:
        await self.ws_client.send_json({"x": x, "y": y})
        return "ok"

    async def set_motor(self, motor_name: str, value: str | int) -> str:
        await self.ws_client.send_json({motor_name: str(value)})
        return "ok"

    async def set_motor_raw(self, motor: int, pwm: int) -> str:
        await self.ws_client.send_json({"motor_raw": {"motor": motor, "pwm": pwm}})
        return "ok"

    async def set_servo(self, index: int, angle: int) -> str:
        await self.ws_client.send_json({f"servo{index}": angle})
        return "ok"

    async def set_led_range(self, start: int, count: int, color: str) -> str:
        await self.ws_client.send_json(
            {"led_set": {"start": start, "count": count, "color": color}}
        )
        return "ok"

    async def set_swap(self, enabled: bool) -> str:
        await self.ws_client.send_json({"swap": enabled})
        return "ok"
