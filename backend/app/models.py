from __future__ import annotations

from enum import Enum
from typing import Literal

from pydantic import BaseModel, Field


class RiskTier(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"


class ClauseType(str, Enum):
    parties = "parties"
    term = "term"
    payment = "payment"
    confidentiality = "confidentiality"
    ip = "ip"
    liability = "liability"
    indemnification = "indemnification"
    termination = "termination"
    dispute = "dispute"
    general = "general"


class SourceSpan(BaseModel):
    start_offset: int
    end_offset: int
    excerpt: str


class NegotiationHint(BaseModel):
    label: str
    suggested_language: str
    rationale: str


class ClauseCard(BaseModel):
    id: str
    heading: str
    clause_type: ClauseType
    original_text: str
    plain_english: str
    risk_tier: RiskTier
    risk_score: int = Field(ge=0, le=100)
    risk_signals: list[str] = Field(default_factory=list)
    anchor: SourceSpan
    negotiation: NegotiationHint | None = None


class AnalyzeRequest(BaseModel):
    title: str | None = None
    text: str


class AnalyzeResponse(BaseModel):
    title: str
    clause_count: int
    high_risk_count: int
    medium_risk_count: int
    low_risk_count: int
    overall_risk: RiskTier
    clauses: list[ClauseCard]
    heat_map: list[dict[str, str | int]]
    disclaimer: str


class DemoContract(BaseModel):
    id: str
    title: str
    matter_hint: str
    text: str
