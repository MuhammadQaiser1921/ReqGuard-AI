from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class AnalyzeRequest(BaseModel):
    text: str = Field(
        min_length=20,
        max_length=50000,
        description="Full requirement document text",
    )
    domain: str | None = Field(
        default=None,
        max_length=80,
        description="Optional domain context",
    )


class RequirementStatement(BaseModel):
    id: str = Field(min_length=2, max_length=16)
    text: str = Field(min_length=1, max_length=1500)
    requirement_type: Literal["functional", "non-functional", "unknown"] = "unknown"


class ImprovedRequirement(BaseModel):
    id: str = Field(min_length=2, max_length=16)
    text: str = Field(min_length=1, max_length=2000)
    summary: str = Field(min_length=1, max_length=300)
    suggestions: list[str] = Field(default_factory=list, max_length=5)


class AmbiguityIssue(BaseModel):
    statement_id: str
    term: str
    issue_type: Literal["vague", "non-testable", "subjective", "incomplete", "weak-quantifier", "unknown"]
    severity: Literal["low", "medium", "high"]
    explanation: str
    suggested_rewrite: str


class ConflictIssue(BaseModel):
    statement_a_id: str
    statement_b_id: str
    conflict_type: Literal["logical", "constraint", "timing", "priority", "scope", "resource", "unknown"]
    severity: Literal["low", "medium", "high"]
    explanation: str
    resolution_suggestion: str


class AnalysisStats(BaseModel):
    statement_count: int = Field(ge=0)
    ambiguity_count: int = Field(ge=0)
    conflict_count: int = Field(ge=0)


class AnalysisReport(BaseModel):
    summary: str
    stats: AnalysisStats
    statements: list[RequirementStatement]
    ambiguities: list[AmbiguityIssue]
    conflicts: list[ConflictIssue]
    improved_requirements: list[ImprovedRequirement]
