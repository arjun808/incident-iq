from fastapi import APIRouter
from app.schemas.incident import IncidentCreate

router = APIRouter(prefix="/incidents", tags=["Incidents"])

@router.post("/validate")
async def validate_incident(incident: IncidentCreate):
    return {
        "status": "validated",
        "service": incident.service,
        "log_count": len(incident.logs)
    }