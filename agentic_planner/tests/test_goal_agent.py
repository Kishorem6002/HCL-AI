from agents.goal_agent import GoalAgent
from llm.client import LLMClient
from schemas.query_schema import QueryResult


def test_goal_agent():

    llm = LLMClient()

    agent = GoalAgent(llm)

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

    result = agent.run(query_result)

    print("\n========== GOAL AGENT ==========")
    print(result.model_dump_json(indent=2))

    assert result is not None
    assert result.primary_goal is not None
    assert result.target_outcome is not None


if __name__ == "__main__":
    test_goal_agent()