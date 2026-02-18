from __future__ import annotations

import argparse
import logging

from llmrobot.agent.orchestrator import MultiStageMissionController
from llmrobot.agent.safety import SafetyAgent
from llmrobot.robot.http_client import RobotHttpClient
from llmrobot.robot.state_store import StateStore
from llmrobot.robot.ws_client import RobotWebSocketClient
from llmrobot.runtime.config import Settings
from llmrobot.runtime.logging import setup_logging
from llmrobot.tools.robot_config import RobotConfigTools
from llmrobot.tools.robot_motion import RobotMotionTools
from llmrobot.tools.safety_tools import SafetyTools


def run_interactive(initial_mission: str | None = None) -> None:
    settings = Settings()
    state_store = StateStore()
    ws_client = RobotWebSocketClient(settings.robot_ws_url, state_store)
    http_client = RobotHttpClient(settings.robot_base_url)
    motion_tools = RobotMotionTools(ws_client)
    config_tools = RobotConfigTools(http_client, state_store)
    safety_tools = SafetyTools(ws_client)
    safety_agent = SafetyAgent(
        low_battery_threshold=settings.low_battery_threshold,
        max_status_age_s=settings.status_stale_after_s,
    )
    controller = MultiStageMissionController(
        settings=settings,
        state_store=state_store,
        safety_agent=safety_agent,
        motion_tools=motion_tools,
        config_tools=config_tools,
        safety_tools=safety_tools,
    )

    ws_client.start()
    mission = (initial_mission or "").strip()

    try:
        while True:
            if not mission:
                mission = input("Naechste Aufgabe (leer zum Beenden): ").strip()
                if not mission:
                    break

            result = controller.run_until_completed(mission)
            print(f"Planner-Status: {result.status}")
            print(f"Zusammenfassung: {result.summary}")

            mission = ""
    finally:
        ws_client.stop()
        http_client.close()


def main() -> None:
    parser = argparse.ArgumentParser(description="LLMRobot runtime")
    parser.add_argument("--mission", default="", help="Initiale High-Level-Mission")
    args = parser.parse_args()

    setup_logging(logging.INFO)
    run_interactive(args.mission)


if __name__ == "__main__":
    main()
