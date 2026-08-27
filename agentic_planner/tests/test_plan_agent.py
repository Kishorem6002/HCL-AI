from agents.plan_agent import PlanAgent
from llm.client import LLMClient
from schemas.query_schema import QueryResult
from schemas.goal_schema import GoalResult


def test_plan_agent():

    llm = LLMClient()

    agent = PlanAgent(llm)

    query_result = QueryResult(
        intent="career learning",
        goal="Become an AI engineer",
        interests=[
            "Artificial Intelligence",
            "Machine Learning",
        ],
        current_skills=[
            "Python",
            "Basic Mathematics",
        ],
        experience_level="beginner",
        previous_learning=[],
        timeline="6 months",
        available_study_time="10 hours per week",
        learning_preferences=[
            "project-based learning"
        ],
        constraints=[],
        additional_information=[],
    )

    goal_result = GoalResult(
        primary_goal="Become an AI engineer",
        target_outcome="Become job-ready for an AI engineering role",
        skill_domain="Artificial Intelligence",
        current_state=[
            "Python",
            "Basic Mathematics",
        ],
        timeline="6 months",
        available_study_time="10 hours per week",
        constraints=[],
        assumptions=[],
    )

    result = agent.run(
        query_result,
        goal_result,
    )

    print("\n========== PLAN AGENT ==========")
    print(result.model_dump_json(indent=2))

    assert result is not None
    assert result.goal is not None
    assert len(result.tasks) > 0
    assert result.status == "finalized"


if __name__ == "__main__":
    test_plan_agent()