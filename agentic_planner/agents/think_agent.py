import json
from typing import Set

from llm.client import LLMClient
from llm.prompts import THINK_AGENT_PROMPT
from schemas.analysis_schema import AnalysisResult
from schemas.goal_schema import GoalResult
from schemas.query_schema import QueryResult


class ThinkAgent:
    """
    Determines whether the planner has enough information
    to generate a reliable learning plan.

    Receives answered_fields so the LLM knows which fields
    have already been answered and must not be re-requested,
    even if their value looks null in the query_result.
    """

    def __init__(self, llm_client: LLMClient):
        self.llm = llm_client

    def run(
        self,
        query_result: QueryResult,
        goal_result: GoalResult,
        answered_fields: Set[str],
    ) -> AnalysisResult:

        context = {
            "query": query_result.model_dump(),
            "goal": goal_result.model_dump(),
            # Sorted list so the LLM gets a deterministic,
            # readable list of already-answered fields.
            "answered_fields": sorted(answered_fields),
        }

        user_prompt = json.dumps(
            context,
            indent=2,
        )

        return self.llm.generate_structured(
            system_prompt=THINK_AGENT_PROMPT,
            user_prompt=user_prompt,
            response_schema=AnalysisResult,
        )