from typing import List

from core.state import ConversationMessage
from llm.client import LLMClient
from llm.prompts import QUERY_AGENT_PROMPT
from schemas.query_schema import QueryResult


class QueryAgent:
    """Understands the user's raw query.

    Accepts the full conversation history so the LLM can parse
    structured Q&A turns rather than a flat concatenated string.
    """

    def __init__(self, llm_client: LLMClient):
        self.llm = llm_client

    def run(
        self,
        conversation_history: List[ConversationMessage],
    ) -> QueryResult:
        """
        Extract a cumulative learner profile from the full
        conversation transcript.
        """

        # Format history as a readable transcript so the LLM
        # can map assistant questions to user answers.
        transcript = "\n".join(
            f"{msg.role}: {msg.content}"
            for msg in conversation_history
        )

        return self.llm.generate_structured(
            system_prompt=QUERY_AGENT_PROMPT,
            user_prompt=transcript,
            response_schema=QueryResult,
        )