from llmrobot.agent.safety import SafetyAgent


def test_safety_allows_fresh_status_with_good_battery() -> None:
    agent = SafetyAgent(low_battery_threshold=6.8, max_status_age_s=1.0)
    result = agent.evaluate({"batteryVoltage": 7.5}, status_age_s=0.2)
    assert result.ok


def test_safety_blocks_low_battery() -> None:
    agent = SafetyAgent(low_battery_threshold=6.8, max_status_age_s=1.0)
    result = agent.evaluate({"batteryVoltage": 6.2}, status_age_s=0.2)
    assert not result.ok
    assert result.reason == "low_battery"


def test_safety_blocks_stale_status() -> None:
    agent = SafetyAgent(low_battery_threshold=6.8, max_status_age_s=1.0)
    result = agent.evaluate({"batteryVoltage": 7.2}, status_age_s=5.0)
    assert not result.ok
    assert result.reason == "status_stale"
