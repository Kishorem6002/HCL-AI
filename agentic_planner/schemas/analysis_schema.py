from enum import Enum
from typing import List

from pydantic import BaseModel, Field, model_validator


class AnalysisStatus(str, Enum):
    NEEDS_INFORMATION = "needs_information"
    READY_FOR_PLANNING = "ready_for_planning"


class MissingInformation(BaseModel):
    field: str

    question: str

    importance: str = "required"


class AnalysisResult(BaseModel):
    """Decision produced by the Think Agent."""

    status: AnalysisStatus

    missing_information: List[MissingInformation] = Field(
        default_factory=list
    )

    rationale: str = ""

    next_action: str = ""

    @model_validator(mode="before")
    @classmethod
    def normalize_llm_output(cls, value):
        if not isinstance(value, dict):
            return value

        missing_information = value.get("missing_information") or []
        value["missing_information"] = [
            item
            if isinstance(item, (dict, MissingInformation))
            else {
                "field": item,
                "question": f"Please provide your {item}.",
            }
            for item in missing_information
        ]

        if not value.get("next_action"):
            value["next_action"] = (
                "ask_user"
                if value.get("status") == AnalysisStatus.NEEDS_INFORMATION
                else "create_plan"
            )

        return value