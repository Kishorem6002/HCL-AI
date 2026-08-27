from core.state import PlannerState
from core.workflow import PlannerWorkflow
from memory.conversation_state import ConversationStateManager
from schemas.analysis_schema import AnalysisResult, AnalysisStatus, MissingInformation
from schemas.plan_schema import LearningPlan, PlanTask
from schemas.query_schema import QueryResult


class FakeQueryAgent:
    def __init__(self):
        self.calls = 0

    def run(self, user_query):
        self.calls += 1
        if self.calls == 1:
            return QueryResult(goal="Become an AI engineer")
        return QueryResult(current_skills=["none"], available_study_time="10 hours")


class FakeGoalAgent:
    def run(self, query_result):
        return query_result


class FakeThinkAgent:
    def __init__(self):
        self.calls = 0

    def run(self, query_result, goal_result):
        self.calls += 1
        if self.calls == 1:
            return AnalysisResult(
                status=AnalysisStatus.NEEDS_INFORMATION,
                missing_information=[
                    MissingInformation(
                        field="current_skills",
                        question="What skills do you currently have?",
                    )
                ],
            )
        return AnalysisResult(
            status=AnalysisStatus.NEEDS_INFORMATION,
            missing_information=[
                MissingInformation(
                    field="current_skills",
                    question="What skills do you currently have?",
                ),
                MissingInformation(
                    field="experience_level",
                    question="What is your experience level?",
                ),
            ],
        )


class FakePlanAgent:
    def run(self, query_result, goal_result):
        return LearningPlan(
            goal=query_result.goal or "goal",
            tasks=[PlanTask(task_id="1", name="plan", description="plan")],
        )


def test_follow_up_merges_profile_and_does_not_repeat_answered_question():
    workflow = PlannerWorkflow(
        FakeQueryAgent(), FakeGoalAgent(), FakeThinkAgent(), FakePlanAgent()
    )
    state = PlannerState(user_query="I want to become an AI engineer")
    memory = ConversationStateManager()
    memory.add_user_message(state, state.user_query)

    state = workflow.process_query(state)
    assert state.status == "needs_information"
    assert state.pending_question_field == "current_skills"
    assert len(state.conversation_history) == 2

    state.answered_fields.add(state.pending_question_field)
    memory.add_user_message(state, "none")
    state.user_query = "\n".join(
        message.content
        for message in state.conversation_history
        if message.role == "user"
    )
    state = workflow.process_query(state)

    assert state.query_result.goal == "Become an AI engineer"
    assert "none" in state.query_result.current_skills
    assert state.pending_question_field == "experience_level"
    assert state.analysis_result.missing_information[0].field == "experience_level"
    assert [message.content for message in state.conversation_history].count(
        "What skills do you currently have?"
    ) == 1
