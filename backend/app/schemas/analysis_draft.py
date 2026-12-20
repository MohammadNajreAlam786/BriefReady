"""Shared internal analysis and scope-comparison draft schemas for all providers.

Providers map their outputs into AnalysisDraft / ScopeCompareDraft without generating IDs.
The backend grounding/validation layer verifies every requirement and brief
field, then assigns sequential backend IDs when producing API responses.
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
        description=(
            "Single exact contiguous verbatim substring copied from the original client request. "
            "Never merge separate sentences with '...' or paraphrase."
        ),
    )
    evidence_quotes: list[str] = Field(
        default_factory=list,
        description=(
            "Optional list of separate exact contiguous verbatim substrings from the client request "
            "when a requirement is supported by multiple statements."
        ),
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


class TemplateFieldDraft(BaseModel):
    """Unvalidated project-specific template field populated by a provider."""

    key: str = Field(..., min_length=1)
    value: str = Field(..., min_length=1)
    status: Literal["Confirmed", "Unclear", "To be confirmed"]


class AnalysisDraft(BaseModel):
    """Normalized internal draft returned by mock and Gemini providers."""

    confirmed_requirements: list[ConfirmedRequirementDraft] = Field(default_factory=list)
    unclear_requirements: list[UnclearRequirementDraft] = Field(default_factory=list)
    missing_information: list[MissingInformationDraft] = Field(default_factory=list)
    project_brief: ProjectBrief
    deliverables_checklist: list[ChecklistItemDraft] = Field(default_factory=list)
    client_questions: list[ClientQuestionDraft] = Field(default_factory=list)
    template_fields: list[TemplateFieldDraft] = Field(default_factory=list)


class AddedChangeDraft(BaseModel):
    """Unvalidated added requirement detected between original and updated requests."""

    title: str = Field(..., min_length=1)
    updated_text: str = Field(..., min_length=1)
    reason: str = Field(..., min_length=1)
    evidence_quote: str = Field(..., min_length=1)
    priority: Literal["High", "Medium", "Low"]
    status: Literal["Confirmed", "Uncertain"] = "Confirmed"


class ModifiedChangeDraft(BaseModel):
    """Unvalidated modified requirement detected between original and updated requests."""

    title: str = Field(..., min_length=1)
    original_text: str = Field(..., min_length=1)
    updated_text: str = Field(..., min_length=1)
    reason: str = Field(..., min_length=1)
    original_evidence_quote: str = Field(..., min_length=1)
    updated_evidence_quote: str = Field(..., min_length=1)
    priority: Literal["High", "Medium", "Low"]
    status: Literal["Confirmed", "Uncertain"] = "Confirmed"


class RemovedChangeDraft(BaseModel):
    """Unvalidated removed requirement detected between original and updated requests."""

    title: str = Field(..., min_length=1)
    original_text: str = Field(..., min_length=1)
    reason: str = Field(..., min_length=1)
    evidence_quote: str = Field(..., min_length=1)
    priority: Literal["High", "Medium", "Low"]
    status: Literal["Confirmed", "Uncertain"] = "Confirmed"


class UncertainChangeDraft(BaseModel):
    """Unvalidated ambiguous or uncertain change candidate."""

    description: str = Field(..., min_length=1)
    original_evidence_quote: str = ""
    updated_evidence_quote: str = ""
    reason: str = Field(..., min_length=1)
    priority: Literal["High", "Medium", "Low"] = "Medium"


class ScopeCompareDraft(BaseModel):
    """Normalized internal scope-comparison draft returned by mock and Gemini providers."""

    added_requirements: list[AddedChangeDraft] = Field(default_factory=list)
    modified_requirements: list[ModifiedChangeDraft] = Field(default_factory=list)
    removed_requirements: list[RemovedChangeDraft] = Field(default_factory=list)
    uncertain_changes: list[UncertainChangeDraft] = Field(default_factory=list)
