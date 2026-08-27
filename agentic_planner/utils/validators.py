from pydantic import BaseModel, Field

from schemas.analysis_schema import AnalysisResult, AnalysisStatus
from schemas.plan_schema import LearningPlan


class ValidatedQuery(BaseModel):
    text: str = Field(min_length=1)


def validate_query(text: str) -> ValidatedQuery:
    return ValidatedQuery(text=text.strip())


def validate_analysis(
    analysis: AnalysisResult,
) -> bool:
    """
    Validate the analysis result from ThinkAgent.

    needs_information: valid only if there is at least one item
                       to ask about.
    ready_for_planning: always valid — the workflow's
                        answered_fields filter handles any
                        stale items in missing_information.
    """

    if analysis.status == AnalysisStatus.NEEDS_INFORMATION:
        return len(analysis.missing_information) > 0

    if analysis.status == AnalysisStatus.READY_FOR_PLANNING:
        return True

    return False


def validate_plan(
    plan: LearningPlan,
) -> bool:

    if not plan.goal:
        return False

    if not plan.tasks:
        return False

    if plan.status != "finalized":
        return False

    return True