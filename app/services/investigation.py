from uuid import UUID
from sqlalchemy import select

from app.db.session import SessionLocal
from app.models.incident import Incident
from app.models.investigation import Investigation
from app.agents.graph import investigation_graph
from datetime import datetime, timezone
from app.schemas.investigation import InvestigationReview
from uuid import UUID, uuid4

class IncidentNotFoundError(Exception):
    pass


class IncidentConflictError(Exception):
    pass

def investigate_incident(
    incident_id: UUID,
    *,
    allow_recovery: bool = False
):
    attempt_id = uuid4()

    # 1. Claim incident in a short transaction
    with SessionLocal.begin() as db:
        incident = db.execute(
            select(Incident)
            .where(Incident.id == incident_id)
            .with_for_update()
        ).scalar_one_or_none()

        if incident is None:
            raise IncidentNotFoundError("Incident not found")

        report = db.execute(
            select(Investigation)
            .where(Investigation.incident_id == incident_id)
        ).scalar_one_or_none()

        if report is not None:
            return {
                "investigation_id": str(report.id),
                "incident_id": str(incident_id),
                "status": incident.status,
                "result": report.result
            }

        allowed = {"pending", "failed"}
        if allow_recovery:
            allowed.add("investigating")

        if incident.status not in allowed:
            raise IncidentConflictError("Incident already investigating")

        incident.status = "investigating"
        incident.investigation_attempt_id = attempt_id

        incident_data = {
            "title": incident.title,
            "service": incident.service,
            "logs": [
                {**log, "source_id": f"log-{i}"}
                for i, log in enumerate(incident.logs, start=1)
            ]
        }

    try:
        # 2. Execute AI workflow outside DB transaction
        state = investigation_graph.invoke({"incident": incident_data})

        # 3. Persist result only if this attempt still owns the incident
        with SessionLocal.begin() as db:
            incident = db.execute(
                select(Incident)
                .where(Incident.id == incident_id)
                .with_for_update()
            ).scalar_one()

            if incident.investigation_attempt_id != attempt_id:
                raise IncidentConflictError("Attempt superseded")

            report = Investigation(
                incident_id=incident_id,
                result=state["result"],
                evidence_valid=state["evidence_valid"],
                validation_errors=state["validation_errors"],
                attempts=state["attempts"],
                review_status=state["review_status"],
                review_reason=state["review_reason"]
            )
            db.add(report)
            incident.status = state["review_status"]
            incident.investigation_attempt_id = None
            db.flush()

            return {
                "investigation_id": str(report.id),
                "incident_id": str(incident_id),
                "status": incident.status,
                "result": report.result
            }

    except Exception:
        # 4. Only the owning attempt can mark failure
        with SessionLocal.begin() as db:
            incident = db.execute(
                select(Incident)
                .where(Incident.id == incident_id)
                .with_for_update()
            ).scalar_one_or_none()

            if (incident is not None and
                    incident.investigation_attempt_id == attempt_id):
                incident.status = "failed"
                incident.investigation_attempt_id = None
        raise
    
def review_investigation(
    incident_id: UUID,
    review: InvestigationReview
):
    with SessionLocal.begin() as db:
        incident = db.execute(
            select(Incident)
            .where(Incident.id == incident_id)
            .with_for_update()
        ).scalar_one_or_none()

        if incident is None:
            raise IncidentNotFoundError("Incident not found")

        report = db.execute(
            select(Investigation)
            .where(Investigation.incident_id == incident_id)
            .with_for_update()
        ).scalar_one_or_none()

        if report is None:
            raise IncidentConflictError("Investigation not ready")

        if report.review_status != "awaiting_approval":
            raise IncidentConflictError("Report cannot be reviewed")

        report.review_status = review.decision
        report.review_comment = review.comment
        report.reviewed_at = datetime.now(timezone.utc)

        incident.status = review.decision

        return {
            "incident_id": str(incident_id),
            "status": report.review_status,
            "review_comment": report.review_comment
        }