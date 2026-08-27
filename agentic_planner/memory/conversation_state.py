from core.state import ConversationMessage, PlannerState


class ConversationStateManager:
    """
    Manages the learner's conversation context.
    """

    def add_user_message(
        self,
        state: PlannerState,
        message: str,
    ) -> PlannerState:

        state.conversation_history.append(
            ConversationMessage(
                role="user",
                content=message,
            )
        )

        return state

    def add_assistant_message(
        self,
        state: PlannerState,
        message: str,
    ) -> PlannerState:

        state.conversation_history.append(
            ConversationMessage(
                role="assistant",
                content=message,
            )
        )

        return state

    def get_history_text(
        self,
        state: PlannerState,
    ) -> str:

        return "\n".join(
            f"{message.role}: {message.content}"
            for message in state.conversation_history
        )