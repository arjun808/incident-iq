from pydantic import BaseModel, Field
from typing import Literal

class LogEntry(BaseModel):
    level: Literal["INFO", "WARNING", "ERROR"]
    message: str

class IncidentCreate(BaseModel):
    title: str
    service: str
    logs: list[LogEntry] = Field(min_length=1)