"""Schemas for goal extraction."""

from pydantic import BaseModel, Field


class Goal(BaseModel):
    """A concrete objective derived from a query."""

    title: str = Field(min_length=1)
    description: str = Field(min_length=1)
    success_criteria: list[str] = Field(default_factory=list)


class GoalResult(BaseModel):
    goals: list[Goal] = Field(min_length=1)
