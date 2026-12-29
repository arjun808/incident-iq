from app.agents.graph import (
    validate_evidence_node,
    route_after_validation,
    review_node
)


def test_guardrails():
    state = {
        "incident": {"logs": [{"source_id": "log-1", "message": "Redis unavailable"}]},
        "chunks": [],
        "attempts": 1,
        "result": {
            "confidence": "high",
            "evidence": [{"source_id": "fake-log", "observation": "Invented evidence"}]
        }
    }

    state.update(validate_evidence_node(state))
    assert state["evidence_valid"] is False
    assert route_after_validation(state) == "retry"
    print("Fabricated evidence: PASS")

    state["attempts"] = 2
    assert route_after_validation(state) == "finish"
    assert review_node(state)["review_status"] == "needs_more_evidence"
    print("Retry limit: PASS")

    state["result"]["evidence"][0]["source_id"] = "log-1"
    state["result"]["confidence"] = "low"
    state.update(validate_evidence_node(state))
    assert review_node(state)["review_status"] == "needs_more_evidence"
    print("Low confidence guardrail: PASS")

    state["result"]["confidence"] = "high"
    assert review_node(state)["review_status"] == "awaiting_approval"
    print("Valid diagnosis routing: PASS")


if __name__ == "__main__":
    test_guardrails()