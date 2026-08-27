from agents.goal_agent import GoalAgent
from agents.plan_agent import PlanAgent
from agents.query_agent import QueryAgent
from agents.think_agent import ThinkAgent

from core.state import PlannerState
from core.workflow import PlannerWorkflow
from llm.client import LLMClient
from memory.conversation_state import ConversationStateManager


class PlannerOrchestrator:

    def __init__(self):

        llm = LLMClient()

        self.query_agent = QueryAgent(llm)
        self.goal_agent = GoalAgent(llm)
        self.think_agent = ThinkAgent(llm)
        self.plan_agent = PlanAgent(llm)

        self.workflow = PlannerWorkflow(
            query_agent=self.query_agent,
            goal_agent=self.goal_agent,
            think_agent=self.think_agent,
            plan_agent=self.plan_agent,
        )

        self.memory = ConversationStateManager()

    def start(
        self,
        user_query: str,
    ) -> PlannerState:

        state = PlannerState(
            user_query=user_query
        )

        self.memory.add_user_message(
            state,
            user_query,
        )

        return self.workflow.process_query(
            state
        )

    def continue_conversation(
        self,
        state: PlannerState,
        user_response: str,
    ) -> PlannerState:
        """
        Record the user's answer in conversation history and
        mark the pending question's field as answered, then
        re-run the workflow.

        The QueryAgent now reads from conversation_history directly,
        so we no longer need to rebuild state.user_query as a
        concatenated string — that approach caused context loss.
        """

        # Mark the field that was just answered before re-running,
        # so answered_fields is current when ThinkAgent runs.
        if state.pending_question_field:
            state.answered_fields.add(
                state.pending_question_field
            )

        self.memory.add_user_message(
            state,
            user_response,
        )

        return self.workflow.process_query(
            state
        )