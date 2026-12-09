
from enum import Enum

from aurix.core.exceptions import (
    InvalidStateTransitionError
)


class ConversationState(str, Enum):

    IDLE = "idle"
    STANDBY = "standby"
    LISTENING = "listening"
    PROCESSING = "processing"
    SPEAKING = "speaking"
    ERROR = "error"
    STOPPED = "stopped"


class ConversationStateMachine:

    TRANSITIONS = {

        ConversationState.IDLE: {
            ConversationState.STANDBY,
            ConversationState.STOPPED
        },

        ConversationState.STANDBY: {
            ConversationState.LISTENING,
            ConversationState.SPEAKING,
            ConversationState.IDLE,
            ConversationState.ERROR,
            ConversationState.STOPPED
        },

        ConversationState.LISTENING: {
            ConversationState.PROCESSING,
            ConversationState.STANDBY,
            ConversationState.IDLE,
            ConversationState.ERROR,
            ConversationState.STOPPED
        },

        ConversationState.PROCESSING: {
            ConversationState.SPEAKING,
            ConversationState.STANDBY,
            ConversationState.IDLE,
            ConversationState.ERROR,
            ConversationState.STOPPED
        },

        ConversationState.SPEAKING: {
            ConversationState.LISTENING,
            ConversationState.STANDBY,
            ConversationState.IDLE,
            ConversationState.ERROR,
            ConversationState.STOPPED
        },

        ConversationState.ERROR: {
            ConversationState.IDLE,
            ConversationState.STOPPED
        },

        ConversationState.STOPPED: set()
    }

    def __init__(self):

        self._state = ConversationState.IDLE

    @property
    def state(self) -> ConversationState:

        return self._state

    def can_transition(
        self,
        target: ConversationState
    ) -> bool:

        return target in self.TRANSITIONS[
            self._state
        ]

    def transition(
        self,
        target: ConversationState
    ) -> None:

        if not self.can_transition(target):

            raise InvalidStateTransitionError(
                f"Invalid transition: "
                f"{self._state.value} -> {target}"
            )

        self._state = target
