from uuid import uuid4
from unittest.mock import patch
from sqlalchemy import select
from app.db.session import SessionLocal
from app.models.incident import Incident
from app.models.investigation import Investigation
from app.services.investigation import investigate_incident


def test_recovery():
    incident_id = uuid4()

    with SessionLocal.begin() as db:
        db.add(Incident(
            id=incident_id,
            title="Recovery test",
            service="test-service",
            logs=[{"message": "Redis unavailable", "level": "ERROR"}],
            status="investigating",
            investigation_attempt_id=uuid4()
        ))

    mock_state = {
        "result": {
            "root_cause": "Redis unavailable",
            "severity": "medium",
            "confidence": "medium",
            "evidence": [{"source_id": "log-1", "observation": "Redis unavailable"}],
            "recommended_actions": ["Check Redis health"],
            "missing_information": []
        },
        "evidence_valid": True,
        "validation_errors": [],
        "attempts": 1,
        "review_status": "awaiting_approval",
        "review_reason": "Ready for review"
    }

    try:
        with patch("app.services.investigation.investigation_graph") as graph:
            graph.invoke.return_value = mock_state

            first = investigate_incident(incident_id, allow_recovery=True)
            second = investigate_incident(incident_id, allow_recovery=True)

            assert first["investigation_id"] == second["investigation_id"]
            assert first["status"] == "awaiting_approval"
            assert graph.invoke.call_count == 1

        with SessionLocal() as db:
            incident = db.get(Incident, incident_id)
            assert incident.investigation_attempt_id is None

        print("Crash recovery and idempotency test: PASS")
    finally:
        # Remove only this test's synthetic data
        with SessionLocal.begin() as db:
            report = db.execute(
                select(Investigation).where(
                    Investigation.incident_id == incident_id
                )
            ).scalar_one_or_none()
            if report:
                db.delete(report)
                db.flush()
            incident = db.get(Incident, incident_id)
            if incident:
                db.delete(incident)


if __name__ == "__main__":
    test_recovery()