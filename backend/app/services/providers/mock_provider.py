"""Deterministic Stage 1 mock provider adapter."""

from app.schemas.analysis_draft import (
    AnalysisDraft,
    ChecklistItemDraft,
    ClientQuestionDraft,
    ConfirmedRequirementDraft,
    MissingInformationDraft,
    ScopeCompareDraft,
    TemplateFieldDraft,
    UnclearRequirementDraft,
)
from app.services.mock_analysis import generate_mock_analysis
from app.services.providers.base import BaseAnalysisProvider
from app.services.scope_service import generate_mock_scope_comparison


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

    async def generate_draft(
        self,
        request_text: str,
        input_language: str = "auto",
        output_language: str = "en",
        project_type: str = "auto",
        grounding_feedback: str | None = None,
    ) -> AnalysisDraft:
        """Generate an AnalysisDraft using the deterministic mock engine."""
        _ = grounding_feedback
        mock_result = generate_mock_analysis(
            request_text,
            input_language=input_language,
            output_language=output_language,
            project_type=project_type,
        )
        template_fields = []
        if mock_result.template_analysis is not None:
            template_fields = [
                TemplateFieldDraft(key=item.key, value=item.value, status=item.status)
                for item in mock_result.template_analysis.fields
            ]

        return AnalysisDraft(
            confirmed_requirements=[
                ConfirmedRequirementDraft(
                    title=item.title,
                    explanation=item.explanation,
                    original_quote=item.original_quote,
                    evidence_quotes=item.evidence_quotes or [item.original_quote],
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
            template_fields=template_fields,
        )

    async def generate_scope_draft(
        self,
        original_request: str,
        updated_request: str,
        original_brief: dict[str, str] | None = None,
        input_language: str = "auto",
        output_language: str = "en",
    ) -> ScopeCompareDraft:
        """Generate a deterministic scope-change comparison draft."""
        return generate_mock_scope_comparison(
            original_request=original_request,
            updated_request=updated_request,
            original_brief=original_brief,
        )
