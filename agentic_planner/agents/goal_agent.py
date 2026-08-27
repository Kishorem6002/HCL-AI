import json

from llm.client import LLMClient
from llm.prompts import GOAL_AGENT_PROMPT
from schemas.goal_schema import GoalResult
from schemas.query_schema import QueryResult


class GoalAgent:
    """Converts extracted information into a structured goal."""

    def __init__(self, llm_client: LLMClient):
        self.llm = llm_client

    def run(
        self,
        query_result: QueryResult,
    ) -> GoalResult:

        user_prompt = json.dumps(
            query_result.model_dump(),
            indent=2,
        )

        return self.llm.generate_structured(
            system_prompt=GOAL_AGENT_PROMPT,
            user_prompt=user_prompt,
            response_schema=GoalResult,
        )