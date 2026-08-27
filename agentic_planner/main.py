from core.orchestrator import PlannerOrchestrator
from schemas.analysis_schema import AnalysisStatus


def print_plan(state):

    plan = state.learning_plan

    print("\n")
    print("=" * 60)
    print("FINALIZED LEARNING PLAN")
    print("=" * 60)

    print(f"\nGoal: {plan.goal}")

    if plan.target_outcome:
        print(
            f"Target Outcome: {plan.target_outcome}"
        )

    print("\nTasks:")

    for task in plan.tasks:

        print(
            f"\n[{task.task_id}] {task.name}"
        )

        print(
            f"    {task.description}"
        )

        if task.executor_type:
            print(
                f"    Executor: {task.executor_type}"
            )

        if task.dependencies:
            print(
                f"    Dependencies: "
                f"{', '.join(task.dependencies)}"
            )

    print("\nMilestones:")

    for milestone in plan.milestones:
        print(f"  - {milestone}")

    print("\nStatus:", plan.status)


def main():

    print("=" * 60)
    print("HCL AI - AGENTIC LEARNING PLANNER")
    print("=" * 60)

    orchestrator = PlannerOrchestrator()

    user_query = input(
        "\nWhat is your learning goal?\n> "
    )

    state = orchestrator.start(
        user_query
    )

    # Ask ONE question per loop iteration, then re-enter.
    # Previously the code iterated state.analysis_result.missing_information
    # inside the loop and called continue_conversation for each item —
    # but after the first answer the workflow re-ran and produced a new
    # missing_information list, making the remaining loop items stale.
    while state.status == "needs_information":

        # Guard: make sure there is a question to ask.
        if (
            not state.analysis_result
            or not state.analysis_result.missing_information
        ):
            break

        # Always ask only the first (most important) pending question.
        next_question = state.analysis_result.missing_information[0].question

        print(f"\nAI: {next_question}")
        answer = input("> ")

        state = orchestrator.continue_conversation(
            state,
            answer,
        )

    if state.status == "plan_finalized":

        print_plan(state)

    else:

        print(
            "\nPlanner stopped with status:",
            state.status,
        )


if __name__ == "__main__":
    main()