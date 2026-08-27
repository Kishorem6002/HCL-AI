from agents.think_agent import ThinkAgent
from llm.client import LLMClient
from schemas.query_schema import QueryResult
from schemas.goal_schema import GoalResult


def test_think_agent():

    llm = LLMClient()

    agent = ThinkAgent(llm)

    query_result = QueryResult(
        intent="career learning",
        goal="Become an AI engineer",
        interests=[
            "Artificial Intelligence"
        ],
        current_skills=[
            "Python"
        ],
        experience_level="beginner",
        previous_learning=[],
        timeline="6 months",
        available_study_time=None,
        learning_preferences=[],
        constraints=[],
        additional_information=[],
    )

    goal_result = GoalResult(
        primary_goal="Become an AI engineer",
        target_outcome="Become job-ready for an AI engineering role",
        skill_domain="Artificial Intelligence",
        current_state=[
            "Python"
        ],
        timeline="6 months",
        available_study_time=None,
        constraints=[],
        assumptions=[],
    )

    result = agent.run(
        query_result,
        goal_result,
    )

    print("\n========== THINK AGENT ==========")
    print(result.model_dump_json(indent=2))

    assert result is not None
    assert result.status is not None


if __name__ == "__main__":
    test_think_agent()