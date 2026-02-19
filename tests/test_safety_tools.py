from llmrobot.tools.safety_tools import SafetyTools


class _DisconnectedWsClient:
    def send_json(self, payload: dict) -> None:
        raise RuntimeError("websocket not connected")


class _ConnectedWsClient:
    def __init__(self) -> None:
        self.sent = []

    def send_json(self, payload: dict) -> None:
        self.sent.append(payload)


def test_emergency_stop_is_non_fatal_if_not_connected() -> None:
    tools = SafetyTools(_DisconnectedWsClient())
    result = tools.emergency_stop("status_stale")
    assert result == "emergency_stop_skipped:status_stale:not_connected"


def test_emergency_stop_sends_commands_when_connected() -> None:
    ws = _ConnectedWsClient()
    tools = SafetyTools(ws)
    result = tools.emergency_stop("test")
    assert result == "emergency_stop:test"
    assert ws.sent[0] == {"x": 0.0, "y": 0.0}
    assert {"motorA": "stop"} in ws.sent
