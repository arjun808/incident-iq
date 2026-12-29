import json
from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from app.rag.hybrid_retriever import hybrid_retrieve
from app.agents.analyzer import analyze_incident


class InvestigationState(TypedDict, total=False):
    incident: dict
    chunks: list[dict]
    result: dict
    evidence_valid: bool
    validation_errors: list[str]
    attempts:int
    review_status: str
    review_reason: str


def retrieve_node(state: InvestigationState):
    incident = state["incident"]

    query = incident["title"] + "\n" + "\n".join(
        log["message"] for log in incident["logs"]
    )

    return {"chunks": hybrid_retrieve(query, top_k=3)}


def analyze_node(state: InvestigationState):
    result = analyze_incident(
        state["incident"],
        state["chunks"],
        state.get("validation_errors", [])
    )

    return {
        "result": result.model_dump(),
        "attempts": state.get("attempts", 0) + 1
    }

def validate_evidence_node(state: InvestigationState):
    allowed_ids = {
        log["source_id"]
        for log in state["incident"]["logs"]
    }

    allowed_ids.update(
        chunk["chunk_id"] for chunk in state["chunks"]
    )

    errors = []
    evidence = state["result"]["evidence"]

    if not evidence:
        errors.append("No supporting evidence")

    for item in evidence:
        if item["source_id"] not in allowed_ids:
            errors.append(
                f"Unknown evidence source: {item['source_id']}"
            )

    return {
        "evidence_valid": not errors,
        "validation_errors": errors
    }

def review_node(state: InvestigationState):
    if not state["evidence_valid"]:
        return {
            "review_status": "needs_more_evidence",
            "review_reason": "Evidence validation failed"
        }

    if state["result"]["confidence"] == "low":
        return {
            "review_status": "needs_more_evidence",
            "review_reason": "Investigation confidence is low"
        }

    return {
        "review_status": "awaiting_approval",
        "review_reason": "Diagnosis ready for engineer review"
    }

def route_after_validation(state: InvestigationState):
    if state["evidence_valid"]:
        return "finish"

    if state["attempts"] < 2:
        return "retry"

    return "finish"

workflow = StateGraph(InvestigationState)

# Register nodes
workflow.add_node("retrieve", retrieve_node)
workflow.add_node("analyze", analyze_node)
workflow.add_node("validate", validate_evidence_node)
workflow.add_node("review", review_node)

# Define execution flow
workflow.add_edge(START, "retrieve")
workflow.add_edge("retrieve", "analyze")
workflow.add_edge("analyze", "validate")

# Conditional routing
workflow.add_conditional_edges(
    "validate",
    route_after_validation,
    {
        "retry": "analyze",
        "finish": "review"
    }
)

workflow.add_edge("review", END)

# Compile executable graph
investigation_graph = workflow.compile()



if __name__ == "__main__":
    result = investigation_graph.invoke({
        "incident": {
            "title": "Payment API timeout",
            "service": "payment-service",
            "logs": [
                {
                    "source_id": "log-1",
                    "message": "Timeout acquiring PostgreSQL connection"
                },
                {
                    "source_id": "log-2",
                    "message": "Connection pool utilization at 100%"
                }
            ]
        }
    })

    print(json.dumps(result["result"], indent=2))
    print("Evidence valid:", result["evidence_valid"])
    print("Validation errors:", result["validation_errors"])