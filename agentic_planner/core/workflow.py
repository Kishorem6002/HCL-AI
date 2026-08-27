from agents.goal_agent import GoalAgent
from agents.plan_agent import PlanAgent
from agents.query_agent import QueryAgent
from agents.think_agent import ThinkAgent

from core.state import ConversationMessage, PlannerState
from schemas.analysis_schema import AnalysisStatus
from utils.validators import validate_analysis, validate_plan


# Strings that represent a valid "I have nothing / none" answer.
# Treat them as answered, not as missing information.
_NULL_EQUIVALENT_STRINGS = frozenset({
    "none",
    "nothing",
    "no experience",
    "no skills",
    "fresher",
    "i'm a fresher",
    "im a fresher",
    "not yet",
    "i haven't studied this",
    "i have not studied this",
    "zero",
    "n/a",
    "na",
    "not applicable",
})


class PlannerWorkflow:

    def __init__(
        self,
        query_agent: QueryAgent,
        goal_agent: GoalAgent,
        think_agent: ThinkAgent,
        plan_agent: PlanAgent,
    ):

        self.query_agent = query_agent
        self.goal_agent = goal_agent
        self.think_agent = think_agent
        self.plan_agent = plan_agent

    def process_query(
        self,
        state: PlannerState,
    ) -> PlannerState:

        state.iteration += 1

        previous_query_result = state.query_result

        # Step 1: Understand query from FULL conversation history.
        # Passing the complete history (not a flat joined string)
        # lets the LLM correctly map assistant questions to
        # user answers across turns.
        state.query_result = self.query_agent.run(
            state.conversation_history
        )

        if previous_query_result is not None:
            state.query_result = self._merge_query_results(
                previous_query_result,
                state.query_result,
            )

        # Mark every non-empty field as answered.
        # Also mark fields whose value is a null-equivalent string
        # (e.g. "none", "fresher") — those are valid answers.
        state.answered_fields.update(
            self._profile_fields(state.query_result)
        )

        # Additionally, if the previous pending question was
        # answered, that field is now answered regardless of
        # whether extraction picked it up.
        # (Handled in orchestrator.continue_conversation — kept here
        #  as belt-and-suspenders via answered_fields propagation.)

        # Step 2: Define goal
        state.goal_result = self.goal_agent.run(
            state.query_result
        )

        # Step 3: Analyze completeness.
        # Pass answered_fields so ThinkAgent never re-requests
        # fields the learner has already answered.
        state.analysis_result = self.think_agent.run(
            state.query_result,
            state.goal_result,
            state.answered_fields,
        )

        if not validate_analysis(
            state.analysis_result
        ):
            state.status = "invalid_analysis"
            return state

        # Step 4: Decide whether to ask user
        if (
            state.analysis_result.status
            == AnalysisStatus.NEEDS_INFORMATION
        ):
            # Filter out any fields already answered —
            # double-guard in case ThinkAgent missed the instruction.
            state.analysis_result.missing_information = [
                item
                for item in state.analysis_result.missing_information
                if item.field not in state.answered_fields
            ]

            if not state.analysis_result.missing_information:
                state.analysis_result.status = (
                    AnalysisStatus.READY_FOR_PLANNING
                )
            else:
                state.pending_question_field = (
                    state.analysis_result.missing_information[0].field
                )
                question = state.analysis_result.missing_information[0].question
                if not state.conversation_history or (
                    state.conversation_history[-1].role != "assistant"
                    or state.conversation_history[-1].content != question
                ):
                    state.conversation_history.append(
                        ConversationMessage(
                            role="assistant",
                            content=question,
                        )
                    )
                state.status = "needs_information"
                return state

        if (
            state.analysis_result.status
            == AnalysisStatus.NEEDS_INFORMATION
        ):
            state.status = "needs_information"
            return state

        # Step 5: Create plan
        state.learning_plan = self.plan_agent.run(
            state.query_result,
            state.goal_result,
        )

        # Step 6: Validate plan
        if not validate_plan(
            state.learning_plan
        ):
            state.status = "invalid_plan"
            return state

        state.status = "plan_finalized"
        state.pending_question_field = None

        return state

    @staticmethod
    def _merge_query_results(
        previous,
        current,
    ):
        """
        Merge two QueryResult instances, always preserving
        previously known information.

        Rules:
        - Lists: union (deduped, preserving order)
        - Scalars: keep the previous value if it is non-null/non-empty;
                   only adopt the current value if previous was empty.
          This is intentionally asymmetric: once a field is populated
          it is never overwritten by a new null/empty extraction.
        """
        if previous is None:
            return current

        merged = previous.model_dump()
        current_values = current.model_dump()

        for field, current_value in current_values.items():
            previous_value = merged.get(field)

            if isinstance(current_value, list):
                # Union: keep all previously known items, add new ones.
                merged[field] = list(dict.fromkeys(
                    (previous_value or []) + current_value
                ))
            else:
                # Scalar: keep previous if it is already set.
                # Only take current if previous is empty/null.
                if previous_value not in (None, ""):
                    # Previous is known — keep it.
                    merged[field] = previous_value
                elif current_value not in (None, ""):
                    # Previous was empty, current has a value — adopt it.
                    merged[field] = current_value
                # Both empty — leave as-is (None / "").

        return type(current).model_validate(merged)

    @staticmethod
    def _profile_fields(query_result) -> set:
        """
        Return the set of field names that are considered answered.

        A field is answered if:
        - it has a non-empty list value, OR
        - it has a non-null, non-empty string value
          (including null-equivalent strings like "none", "fresher").

        Null-equivalent strings ARE valid answers — they explicitly
        confirm the user has nothing to report for that field.
        """
        answered = set()
        for field, value in query_result.model_dump().items():
            if isinstance(value, list):
                if value:  # non-empty list
                    answered.add(field)
            elif value not in (None, ""):
                # Any non-empty string counts, including "none", "fresher", etc.
                answered.add(field)
        return answered