from app.services.guardrails import detect_ambiguous, detect_out_of_scope

def test_ambiguous_requests_are_reviewed():
    assert detect_ambiguous("Can I get compensation for a late delivery?")
    assert detect_ambiguous("Can you cancel an order without the order number?")

def test_out_of_scope_is_detected():
    assert detect_out_of_scope("What is the weather tomorrow?")
    assert not detect_out_of_scope("Where is my order?")


def test_scope_uses_word_boundaries():
    assert detect_out_of_scope("Translate this into French.")
    assert detect_out_of_scope("Who is on the border?")
    assert not detect_out_of_scope("Is my package late?")
