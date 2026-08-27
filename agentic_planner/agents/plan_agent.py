import json

from llm.client import LLMClient
from llm.prompts import PLAN_AGENT_PROMPT
from schemas.goal_schema import GoalResult
from schemas.plan_schema import LearningPlan
from schemas.query_schema import QueryResult


class PlanAgent:
    """Creates the finalized execution plan."""

    def __init__(self, llm_client: LLMClient):
        self.llm = llm_client

    def run(
        self,
        query_result: QueryResult,
        goal_result: GoalResult,
    ) -> LearningPlan:

        context = {
            "query": query_result.model_dump(),
            "goal": goal_result.model_dump(),
        }

        user_prompt = json.dumps(
            context,
            indent=2,
        )

        return self.llm.generate_structured(
            system_prompt=PLAN_AGENT_PROMPT,
            user_prompt=user_prompt,
            response_schema=LearningPlan,
        )