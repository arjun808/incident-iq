from typing import Literal
from pydantic import BaseModel, Field


class Evidence(BaseModel):
    source_id: str
    observation: str


class InvestigationResult(BaseModel):
    root_cause: str
    severity: Literal["low", "medium", "high", "critical"]
    confidence: Literal["low", "medium", "high"]
    evidence: list[Evidence]
    recommended_actions: list[str]
    missing_information: list[str] = Field(default_factory=list)


class InvestigationReview(BaseModel):
    decision: Literal["approved", "rejected"]
    comment: str = Field(min_length=1, max_length=2000)