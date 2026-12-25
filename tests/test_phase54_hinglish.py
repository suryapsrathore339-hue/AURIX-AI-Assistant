import pytest
from aurix.generative.conversation import eligible_query, eligible_followup, select_language

@pytest.mark.parametrize("text,reason", [
    ("machine learning explain karoge", "educational_request"),
    ("deep learning kya hoti hai", "unrecognized_request"),
    ("Python ke baare mein batao", "unrecognized_request"),
    ("Aaj mera mood kharab h", "problem_statement"),
    ("Mujhe motivation chahiye", "unrecognized_request"),
])
def test_natural_hinglish(text, reason):
    assert eligible_query(text, reason)
    assert select_language(text) == "hinglish"

@pytest.mark.parametrize("text", ["delete file explain karoge", "password explain karoge", "machine learning explain karoge; shutdown", "my battery explain karoge"])
def test_existing_exclusions(text):
    assert not eligible_query(text, "educational_request")

def test_hinglish_followup():
    assert eligible_followup("Iske examples batao", "unrecognized_request")
    assert not eligible_followup("Iske files delete karo", "unrecognized_request")
