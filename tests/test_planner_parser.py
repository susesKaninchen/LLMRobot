from llmrobot.agent.orchestrator import parse_planner_decision


def test_parse_planner_decision_from_json() -> None:
    decision = parse_planner_decision(
        '{"status":"COMPLETED","summary":"done","next_task":""}'
    )
    assert decision.status == "COMPLETED"
    assert decision.summary == "done"
    assert decision.completed


def test_parse_planner_decision_from_text_with_json_block() -> None:
    raw = "Result:\n{\"status\":\"IN_PROGRESS\",\"summary\":\"continue\",\"next_task\":\"check status\"}"
    decision = parse_planner_decision(raw)
    assert decision.status == "IN_PROGRESS"
    assert decision.next_task == "check status"


def test_parse_planner_decision_fallback() -> None:
    decision = parse_planner_decision("not-json")
    assert decision.status == "IN_PROGRESS"
    assert "fallback" in decision.summary


def test_parse_planner_decision_from_python_dict_string() -> None:
    decision = parse_planner_decision(
        "{'status': 'COMPLETED', 'summary': 'ok', 'next_task': ''}"
    )
    assert decision.status == "COMPLETED"
    assert decision.summary == "ok"


def test_parse_planner_decision_from_dict_object() -> None:
    decision = parse_planner_decision(
        {"status": "COMPLETED", "summary": "ok", "next_task": ""}
    )
    assert decision.status == "COMPLETED"
