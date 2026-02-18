from __future__ import annotations

import argparse
import asyncio
import logging

from llmrobot.agent.orchestrator import MissionAgent
from llmrobot.agent.safety import SafetyAgent
from llmrobot.robot.http_client import RobotHttpClient
from llmrobot.robot.state_store import StateStore
from llmrobot.robot.ws_client import RobotWebSocketClient
from llmrobot.runtime.config import Settings
from llmrobot.runtime.logging import setup_logging
from llmrobot.tools.safety_tools import SafetyTools


async def _run(mission: str) -> None:
    settings = Settings()
    state_store = StateStore()
    ws_client = RobotWebSocketClient(settings.robot_ws_url, state_store)
    http_client = RobotHttpClient(settings.robot_base_url)
    safety_tools = SafetyTools(ws_client)
    safety_agent = SafetyAgent(
        low_battery_threshold=settings.low_battery_threshold,
        max_status_age_s=settings.status_stale_after_s,
    )
    mission_agent = MissionAgent(
        state_store=state_store,
        safety_agent=safety_agent,
        safety_tools=safety_tools,
        loop_hz=settings.loop_hz,
    )

    listener_task = asyncio.create_task(ws_client.listen_forever())
    try:
        await mission_agent.run_once(mission)
    finally:
        listener_task.cancel()
        await ws_client.close()
        http_client.close()


def main() -> None:
    parser = argparse.ArgumentParser(description="LLMRobot runtime")
    parser.add_argument("--mission", default="safe-idle", help="High-level mission goal")
    args = parser.parse_args()

    setup_logging(logging.INFO)
    asyncio.run(_run(args.mission))


if __name__ == "__main__":
    main()
