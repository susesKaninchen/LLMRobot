from __future__ import annotations

import asyncio
import logging

from llmrobot.agent.safety import SafetyAgent
from llmrobot.robot.state_store import StateStore
from llmrobot.tools.safety_tools import SafetyTools

logger = logging.getLogger(__name__)


class MissionAgent:
    def __init__(
        self,
        state_store: StateStore,
        safety_agent: SafetyAgent,
        safety_tools: SafetyTools,
        loop_hz: float,
    ) -> None:
        self.state_store = state_store
        self.safety_agent = safety_agent
        self.safety_tools = safety_tools
        self.loop_hz = loop_hz

    async def run_once(self, mission: str) -> str:
        result = self.safety_agent.evaluate(
            latest_status=self.state_store.get_latest(),
            status_age_s=self.state_store.age_seconds(),
        )

        if not result.ok:
            logger.warning("Safety check failed: %s", result.reason)
            return await self.safety_tools.emergency_stop(result.reason)

        # Placeholder for upcoming smolagents integration.
        logger.info("Mission step accepted: %s", mission)
        await self.safety_tools.neutral_drive()
        return "step_done"

    async def run_forever(self, mission: str) -> None:
        period_s = 1.0 / self.loop_hz
        while True:
            await self.run_once(mission)
            await asyncio.sleep(period_s)
