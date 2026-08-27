from typing import List, Optional

from pydantic import BaseModel, Field

from schemas.analysis_schema import AnalysisResult
from schemas.goal_schema import GoalResult
from schemas.plan_schema import LearningPlan
from schemas.query_schema import QueryResult


class ConversationMessage(BaseModel):
    role: str
    content: str


class PlannerState(BaseModel):
    """
    Shared state passed between all planner agents.
    """

    user_query: str = ""

    conversation_history: List[ConversationMessage] = Field(
        default_factory=list
    )

    answered_fields: set[str] = Field(
        default_factory=set
    )

    pending_question_field: Optional[str] = None

    query_result: Optional[QueryResult] = None

    goal_result: Optional[GoalResult] = None

    analysis_result: Optional[AnalysisResult] = None

    learning_plan: Optional[LearningPlan] = None

    status: str = "started"

    iteration: int = 0