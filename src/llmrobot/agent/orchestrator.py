from __future__ import annotations

import ast
import json
import logging
import re
import time
from dataclasses import dataclass
from typing import Any

from smolagents import CodeAgent, OpenAIServerModel, ToolCallingAgent, tool

from llmrobot.agent.safety import SafetyAgent
from llmrobot.robot.state_store import StateStore
from llmrobot.runtime.config import Settings
from llmrobot.tools.robot_config import RobotConfigTools
from llmrobot.tools.robot_motion import RobotMotionTools
from llmrobot.tools.safety_tools import SafetyTools

logger = logging.getLogger(__name__)

PLANNER_INSTRUCTIONS = """
Du bist der Planner-Agent fuer eine mehrstufige Robotersteuerung.
Du hast zwei Teammitglieder:
- coder_agent: fuer Berechnungen, Python-basierte Auswertungen, kurze Hilfsprogramme
- robot_tool_agent: fuer direkte Robotersteuerung ueber verfuegbare Tools

Arbeitsregeln:
1. Plane den naechsten sinnvollen Schritt zur Mission.
2. Rufe bei Bedarf genau den passenden Teamkollegen auf.
3. Nutze robot_tool_agent fuer echte Robot-Aktionen und Statusabfragen.
4. Wenn die Mission noch nicht fertig ist, gib IN_PROGRESS zurueck.
5. Wenn die Mission abgeschlossen ist, gib COMPLETED zurueck.
6. Antworte als gueltiges JSON-Objekt ohne Markdown.

JSON-Schema:
{
  "status": "IN_PROGRESS" | "COMPLETED",
  "summary": "kurze Zusammenfassung der aktuellen Lage",
  "next_task": "naechster konkreter Schritt (leer wenn COMPLETED)"
}
"""


@dataclass
class PlannerDecision:
    status: str
    summary: str
    next_task: str
    raw_output: str

    @property
    def completed(self) -> bool:
        return self.status.upper() == "COMPLETED"


def _parse_planner_payload(raw_output: Any) -> dict[str, Any] | None:
    if isinstance(raw_output, dict):
        return raw_output

    text = str(raw_output).strip()
    if not text:
        return None

    try:
        payload = json.loads(text)
        if isinstance(payload, dict):
            return payload
    except json.JSONDecodeError:
        pass

    match = re.search(r"\{[\s\S]*\}", text)
    if match:
        snippet = match.group(0)
        try:
            payload = json.loads(snippet)
            if isinstance(payload, dict):
                return payload
        except json.JSONDecodeError:
            pass
        try:
            payload = ast.literal_eval(snippet)
            if isinstance(payload, dict):
                return payload
        except (SyntaxError, ValueError):
            pass

    try:
        payload = ast.literal_eval(text)
        if isinstance(payload, dict):
            return payload
    except (SyntaxError, ValueError):
        return None
    return None


def parse_planner_decision(raw_output: Any) -> PlannerDecision:
    data = _parse_planner_payload(raw_output)
    raw_text = str(raw_output)
    if data is None:
        return PlannerDecision(
            status="IN_PROGRESS",
            summary="Planner output was not parseable, continuing with fallback.",
            next_task="Replan with stricter JSON output.",
            raw_output=raw_text,
        )

    status = str(data.get("status", "IN_PROGRESS")).upper()
    if status not in {"IN_PROGRESS", "COMPLETED"}:
        status = "IN_PROGRESS"

    summary = str(data.get("summary", ""))
    next_task = str(data.get("next_task", ""))
    return PlannerDecision(status=status, summary=summary, next_task=next_task, raw_output=raw_text)


class MultiStageMissionController:
    def __init__(
        self,
        settings: Settings,
        state_store: StateStore,
        safety_agent: SafetyAgent,
        motion_tools: RobotMotionTools,
        config_tools: RobotConfigTools,
        safety_tools: SafetyTools,
    ) -> None:
        self.settings = settings
        self.state_store = state_store
        self.safety_agent = safety_agent
        self.motion_tools = motion_tools
        self.config_tools = config_tools
        self.safety_tools = safety_tools

        self.model = OpenAIServerModel(
            model_id=settings.openai_model,
            api_base=settings.openai_base_url,
            api_key=settings.openai_api_key,
        )

        self.robot_tool_agent = ToolCallingAgent(
            name="robot_tool_agent",
            description="Fuehrt direkte Roboteraktionen aus und liest Robot-Status.",
            tools=self._build_robot_tools(),
            model=self.model,
            max_steps=10,
        )
        self.coder_agent = CodeAgent(
            name="coder_agent",
            description="Fuehrt Berechnungen und Python-Auswertungen durch.",
            tools=[],
            model=self.model,
            max_steps=10,
            additional_authorized_imports=["math", "json", "statistics"],
        )
        self.planner_agent = ToolCallingAgent(
            name="planner_agent",
            description="Plant und delegiert Aufgaben im mehrstufigen Kontrollloop.",
            tools=[],
            model=self.model,
            managed_agents=[self.coder_agent, self.robot_tool_agent],
            instructions=PLANNER_INSTRUCTIONS,
            max_steps=settings.planner_max_steps,
        )

    def _build_robot_tools(self):
        motion_tools = self.motion_tools
        config_tools = self.config_tools
        safety_tools = self.safety_tools
        state_store = self.state_store

        @tool
        def drive_xy(x: float, y: float) -> str:
            """Faehrt den Roboter per Joystickachsen.
            Args:
                x: Lenkwert in -1.0 bis 1.0.
                y: Fahrwert in -1.0 bis 1.0.
            """
            return motion_tools.drive_xy(x, y)

        @tool
        def set_motor(motor_name: str, value: str) -> str:
            """Steuert einen Motor direkt.
            Args:
                motor_name: Motorname, z. B. motorA.
                value: Wert wie forward, backward, stop oder PWM-String.
            """
            return motion_tools.set_motor(motor_name, value)

        @tool
        def set_servo(index: int, angle: int) -> str:
            """Setzt einen Servo-Winkel.
            Args:
                index: Servo-Index 0 bis 2.
                angle: Zielwinkel 0 bis 180.
            """
            return motion_tools.set_servo(index, angle)

        @tool
        def set_led_range(start: int, count: int, color: str) -> str:
            """Setzt einen LED-Bereich.
            Args:
                start: Start-Index.
                count: Anzahl LEDs.
                color: Farbe als Hex, z. B. #00FF00.
            """
            return motion_tools.set_led_range(start, count, color)

        @tool
        def get_latest_status() -> dict:
            """Liefert den letzten Robot-Status aus dem WebSocket-Cache."""
            return config_tools.get_latest_status()

        @tool
        def get_status_age_seconds() -> float:
            """Liefert das Alter des letzten Status in Sekunden."""
            return state_store.age_seconds()

        @tool
        def get_config() -> dict:
            """Liest die aktuelle Roboter-Konfiguration per HTTP."""
            return config_tools.get_config()

        @tool
        def emergency_stop(reason: str) -> str:
            """Stoppt den Roboter sofort.
            Args:
                reason: Kurze Begruendung fuer den Stop.
            """
            return safety_tools.emergency_stop(reason)

        return [
            drive_xy,
            set_motor,
            set_servo,
            set_led_range,
            get_latest_status,
            get_status_age_seconds,
            get_config,
            emergency_stop,
        ]

    def run_cycle(self, mission: str, cycle_index: int) -> PlannerDecision:
        safety_result = self.safety_agent.evaluate(
            latest_status=self.state_store.get_latest(),
            status_age_s=self.state_store.age_seconds(),
        )
        if not safety_result.ok:
            logger.warning("Safety check failed: %s", safety_result.reason)
            self.safety_tools.emergency_stop(safety_result.reason)

        status_snapshot = self.state_store.get_latest()
        status_age = self.state_store.age_seconds()
        task = (
            f"Mission: {mission}\n"
            f"Cycle: {cycle_index}\n"
            f"Status age seconds: {status_age:.2f}\n"
            f"Latest status JSON: {json.dumps(status_snapshot, ensure_ascii=True)}\n"
            "Entscheide und delegiere, dann antworte im JSON-Schema."
        )

        raw_output = self.planner_agent.run(task, reset=False)
        decision = parse_planner_decision(raw_output)
        logger.info(
            "Planner decision cycle=%s status=%s summary=%s",
            cycle_index,
            decision.status,
            decision.summary,
        )
        return decision

    def run_until_completed(self, mission: str) -> PlannerDecision:
        for cycle_index in range(1, self.settings.max_cycles_per_mission + 1):
            decision = self.run_cycle(mission, cycle_index)
            if decision.completed:
                return decision
            time.sleep(self.settings.loop_sleep_seconds)

        return PlannerDecision(
            status="COMPLETED",
            summary="Mission cycle limit reached. Handing control back to user.",
            next_task="",
            raw_output="cycle_limit",
        )
