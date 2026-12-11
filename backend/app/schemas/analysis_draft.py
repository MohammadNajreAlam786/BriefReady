"""Shared internal analysis draft schema for all providers.

Providers map their outputs into AnalysisDraft without generating IDs.
The backend grounding/validation layer verifies every requirement and brief
field, then assigns sequential backend IDs when producing AnalyzeResponse.
"""

from typing import Literal
from pydantic import BaseModel, Field
from app.schemas.response import ProjectBrief


class ConfirmedRequirementDraft(BaseModel):
    """Unvalidated confirmed requirement produced by a provider."""

    title: str = Field(..., min_length=1)
    explanation: str = Field(..., min_length=1)
    original_quote: str = Field(
        ...,
        min_length=1,
        description="Exact verbatim substring copied from the original client request.",
    )


class UnclearRequirementDraft(BaseModel):
    """Unvalidated ambiguous requirement produced by a provider."""

    requirement: str = Field(..., min_length=1)
    original_wording: str = Field(
        ...,
        min_length=1,
        description="Exact verbatim ambiguous phrase copied from the original request.",
    )
    why_clarification_needed: str = Field(..., min_length=1)


class MissingInformationDraft(BaseModel):
    """Unvalidated missing decision produced by a provider."""

    missing_decision: str = Field(..., min_length=1)
    why_it_matters: str = Field(..., min_length=1)
    suggested_clarification: str = Field(..., min_length=1)


class ChecklistItemDraft(BaseModel):
    """Unvalidated checklist item produced by a provider."""

    text: str = Field(..., min_length=1)


class ClientQuestionDraft(BaseModel):
    """Unvalidated client clarification question produced by a provider."""

    question: str = Field(..., min_length=1)
    priority: Literal["High", "Medium", "Low"]


class AnalysisDraft(BaseModel):
    """Normalized internal draft returned by mock and Gemini providers."""

    confirmed_requirements: list[ConfirmedRequirementDraft] = Field(default_factory=list)
    unclear_requirements: list[UnclearRequirementDraft] = Field(default_factory=list)
    missing_information: list[MissingInformationDraft] = Field(default_factory=list)
    project_brief: ProjectBrief
    deliverables_checklist: list[ChecklistItemDraft] = Field(default_factory=list)
    client_questions: list[ClientQuestionDraft] = Field(default_factory=list)
