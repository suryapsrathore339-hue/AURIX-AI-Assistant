
import pytest

from aurix.conversation.states import (
    ConversationState,
    ConversationStateMachine
)

from aurix.core.exceptions import (
    InvalidStateTransitionError
)


@pytest.fixture
def machine():
    return ConversationStateMachine()


def test_initial_state(machine):

    assert machine.state == ConversationState.IDLE


def test_idle_to_standby(machine):

    machine.transition(ConversationState.STANDBY)

    assert machine.state == ConversationState.STANDBY


def test_standby_to_listening(machine):

    machine.transition(ConversationState.STANDBY)
    machine.transition(ConversationState.LISTENING)

    assert machine.state == ConversationState.LISTENING


def test_listening_to_processing(machine):

    machine.transition(ConversationState.STANDBY)
    machine.transition(ConversationState.LISTENING)
    machine.transition(ConversationState.PROCESSING)

    assert machine.state == ConversationState.PROCESSING


def test_processing_to_speaking(machine):

    machine.transition(ConversationState.STANDBY)
    machine.transition(ConversationState.LISTENING)
    machine.transition(ConversationState.PROCESSING)
    machine.transition(ConversationState.SPEAKING)

    assert machine.state == ConversationState.SPEAKING


def test_invalid_transition(machine):

    with pytest.raises(InvalidStateTransitionError):
        machine.transition(ConversationState.PROCESSING)


def test_error_recovery(machine):

    machine.transition(ConversationState.STANDBY)
    machine.transition(ConversationState.ERROR)
    machine.transition(ConversationState.IDLE)

    assert machine.state == ConversationState.IDLE


def test_stopped_is_terminal(machine):

    machine.transition(ConversationState.STOPPED)

    with pytest.raises(InvalidStateTransitionError):
        machine.transition(ConversationState.IDLE)
