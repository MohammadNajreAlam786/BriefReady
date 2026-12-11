"""Deterministic Stage 1 mock provider adapter."""

from app.schemas.analysis_draft import (
    AnalysisDraft,
    ChecklistItemDraft,
    ClientQuestionDraft,
    ConfirmedRequirementDraft,
    MissingInformationDraft,
    UnclearRequirementDraft,
)
from app.services.mock_analysis import generate_mock_analysis
from app.services.providers.base import BaseAnalysisProvider


class MockAnalysisProvider(BaseAnalysisProvider):
    """Deterministic Stage 1 mock provider adapter."""

    provider_name = "mock"
    is_mock = True

    def is_configured(self) -> bool:
        return True

    def configuration_status(self) -> str:
        return "available"

    def validate_config(self) -> None:
        return None

    async def generate_draft(self, request_text: str) -> AnalysisDraft:
        """Generate an AnalysisDraft using the Stage 1 deterministic mock engine."""
        mock_result = generate_mock_analysis(request_text)
        return AnalysisDraft(
            confirmed_requirements=[
                ConfirmedRequirementDraft(
                    title=item.title,
                    explanation=item.explanation,
                    original_quote=item.original_quote,
                )
                for item in mock_result.confirmed_requirements
            ],
            unclear_requirements=[
                UnclearRequirementDraft(
                    requirement=item.requirement,
                    original_wording=item.original_wording,
                    why_clarification_needed=item.why_clarification_needed,
                )
                for item in mock_result.unclear_requirements
            ],
            missing_information=[
                MissingInformationDraft(
                    missing_decision=item.missing_decision,
                    why_it_matters=item.why_it_matters,
                    suggested_clarification=item.suggested_clarification,
                )
                for item in mock_result.missing_information
            ],
            project_brief=mock_result.project_brief,
            deliverables_checklist=[
                ChecklistItemDraft(text=item.text)
                for item in mock_result.deliverables_checklist
            ],
            client_questions=[
                ClientQuestionDraft(question=item.question, priority=item.priority)
                for item in mock_result.client_questions
            ],
        )
