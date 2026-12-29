from fastapi import APIRouter, status
from app.schemas.incident import IncidentCreate
from app.models.incident import Incident
from app.db.session import SessionLocal
from fastapi import HTTPException
from uuid import UUID
from app.models.investigation import Investigation
from app.schemas.investigation import InvestigationReview
from sqlalchemy import select
import asyncio
import logging
from app.queues.producer import enqueue_investigation

from app.services.investigation import review_investigation
logger = logging.getLogger(__name__)


from app.services.investigation import (
    investigate_incident,
    IncidentNotFoundError,
    IncidentConflictError
)



router = APIRouter(
    prefix="/incidents",
    tags=["Incidents"]
)


@router.post("/validate")
async def validate_incident(incident: IncidentCreate):
    return {
        "status": "validated",
        "service": incident.service,
        "log_count": len(incident.logs)
    }


@router.post("", status_code=status.HTTP_201_CREATED)
def create_incident(incident: IncidentCreate):
    with SessionLocal.begin() as db:
        new_incident = Incident(
            title=incident.title,
            service=incident.service,
            logs=[log.model_dump(mode="json") for log in incident.logs],
            status="pending"
        )

        db.add(new_incident)
        db.flush()

        return {
            "incident_id": str(new_incident.id),
            "status": new_incident.status
        }

@router.post("/{incident_id}/investigate", status_code=202)
def start_investigation(incident_id: UUID):
    with SessionLocal() as db:
        incident = db.get(Incident, incident_id)

        if incident is None:
            raise HTTPException(404, "Incident not found")

        if incident.status not in ("pending", "investigating"):
            raise HTTPException(409, "Incident already processed or failed")

    try:
        job_id = asyncio.run(
            enqueue_investigation(incident_id),
            loop_factory=asyncio.SelectorEventLoop
        )
    except Exception:
        logger.exception("Failed to enqueue investigation")
        raise HTTPException(503, "Investigation queue unavailable")

    return {
        "incident_id": str(incident_id),
        "job_id": job_id,
        "status": "accepted"
    }


@router.get("/{incident_id}")
def get_incident(incident_id: UUID):
    with SessionLocal() as db:
        incident = db.get(Incident, incident_id)

        if incident is None:
            raise HTTPException(
                status_code=404,
                detail="Incident not found"
            )

        return {
            "incident_id": str(incident.id),
            "title": incident.title,
            "service": incident.service,
            "logs": incident.logs,
            "status": incident.status,
            "created_at": incident.created_at
        }        

@router.get("/{incident_id}/investigation")
def get_investigation(incident_id: UUID):
    with SessionLocal() as db:
        stmt = select(Investigation).where(
            Investigation.incident_id == incident_id
        )

        report = db.execute(stmt).scalar_one_or_none()

        if report is None:
            raise HTTPException(
                status_code=404,
                detail="Investigation not found"
            )

        return {
            "investigation_id": str(report.id),
            "incident_id": str(report.incident_id),
            "result": report.result,
            "evidence_valid": report.evidence_valid,
            "attempts": report.attempts,
            "review_status": report.review_status,
            "review_reason": report.review_reason,
            "review_comment": report.review_comment,
            "reviewed_at": report.reviewed_at
        }

@router.post("/{incident_id}/investigation/review")
def review_incident(
    incident_id: UUID,
    review: InvestigationReview
):
    try:
        return review_investigation(incident_id, review)
    except IncidentNotFoundError as exc:
        raise HTTPException(404, detail=str(exc))
    except IncidentConflictError as exc:
        raise HTTPException(409, detail=str(exc))