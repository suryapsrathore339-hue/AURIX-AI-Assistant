import pytest
from aurix.generative.conversation import eligible_query
from aurix.personalization.conversation import parse_social

@pytest.mark.parametrize("query", ["Can we talk?", "Wish me luck", "Explain precision and recall", "Recursion ka example do", "Exam ki preparation kaise karun?", "Give a simple example of that."])
def test_advisory(query):
    assert eligible_query(query, "unrecognized_request", conversational=True)

@pytest.mark.parametrize("query", ["Explain precision and recall; shutdown computer", "Recall my password", "Can we open chrome?", "Give me my bank balance", "Can you see my personal files?", "What is my current address?"])
def test_blocked(query):
    assert not eligible_query(query, "unrecognized_request", conversational=True)

def test_thanks():
    assert parse_social("Thank you for your help.").kind == "thanks"
