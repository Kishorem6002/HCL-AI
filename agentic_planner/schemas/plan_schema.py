from typing import List, Optional

from pydantic import BaseModel, Field


class PlanTask(BaseModel):
    """One task that the Executor Agent can later execute."""

    task_id: str

    name: str

    description: str

    executor_type: Optional[str] = None

    dependencies: List[str] = Field(
        default_factory=list
    )


class LearningPlan(BaseModel):
    """Finalized plan created by the Plan Agent."""

    goal: str

    target_outcome: Optional[str] = None

    tasks: List[PlanTask] = Field(
        default_factory=list
    )

    milestones: List[str] = Field(
        default_factory=list
    )

    status: str = "finalized"