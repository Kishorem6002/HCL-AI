from typing import List, Optional

from pydantic import BaseModel, Field, field_validator


class QueryResult(BaseModel):
    """Structured understanding of the user's query."""

    intent: Optional[str] = None

    goal: Optional[str] = None

    interests: List[str] = Field(
        default_factory=list
    )

    current_skills: List[str] = Field(
        default_factory=list
    )

    experience_level: Optional[str] = None

    previous_learning: List[str] = Field(
        default_factory=list
    )

    timeline: Optional[str] = None

    available_study_time: Optional[str] = None

    learning_preferences: List[str] = Field(
        default_factory=list
    )

    constraints: List[str] = Field(
        default_factory=list
    )

    additional_information: List[str] = Field(
        default_factory=list
    )

    @field_validator(
        "intent",
        "goal",
        "experience_level",
        "timeline",
        "available_study_time",
        mode="before",
    )
    @classmethod
    def normalize_scalar_values(cls, value):
        if value is None or isinstance(value, str):
            return value
        if isinstance(value, dict):
            return ", ".join(
                f"{key}: {item}" if item is not None else str(key)
                for key, item in value.items()
            )
        return str(value)

    @field_validator(
        "interests",
        "current_skills",
        "previous_learning",
        "learning_preferences",
        "constraints",
        "additional_information",
        mode="before",
    )
    @classmethod
    def normalize_empty_lists(cls, value):
        if value is None:
            return []
        if isinstance(value, str):
            return [value]
        if isinstance(value, dict):
            return [
                f"{key}: {item}" if item is not None else str(key)
                for key, item in value.items()
            ]
        return value