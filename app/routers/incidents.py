from fastapi import APIRouter, status
from app.schemas.incident import IncidentCreate
from app.models.incident import Incident
from app.db.session import SessionLocal
from fastapi import HTTPException
from uuid import UUID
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