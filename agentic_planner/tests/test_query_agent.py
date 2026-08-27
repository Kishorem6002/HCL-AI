from agents.query_agent import QueryAgent
from llm.client import LLMClient


def test_query_agent():

    llm = LLMClient()

    agent = QueryAgent(llm)

    query = """
    I want to become an AI engineer.
    I know basic Python and some mathematics.
    I can study for 10 hours per week.
    I have 6 months to learn.
    """

    result = agent.run(query)

    print("\n========== QUERY AGENT ==========")
    print(result.model_dump_json(indent=2))

    assert result is not None
    assert result.goal is not None


if __name__ == "__main__":
    test_query_agent()