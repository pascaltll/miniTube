import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from ytmini.steam import kb_event  # noqa: E402


def test_letters_digits_space():
    assert kb_event("a") == ("a", "KeyA", 65, "a")
    assert kb_event("Q") == ("Q", "KeyQ", 81, "Q")
    assert kb_event("7") == ("7", "Digit7", 55, "7")
    assert kb_event(" ") == (" ", "Space", 32, " ")


def test_accents_dropped_and_specials():
    assert kb_event("á")[1] == "KeyA"
    assert kb_event("ñ")[1] == "KeyN"
    assert kb_event("Backspace")[2] == 8
    assert kb_event("Enter")[3] == "\r"
    assert kb_event("€") is None
    assert kb_event("") is None


def test_needs_wake():
    from ytmini.steam import needs_wake
    assert needs_wake(10.0, None)
    assert not needs_wake(10.0, 9.5)
    assert needs_wake(10.0, 8.0)
