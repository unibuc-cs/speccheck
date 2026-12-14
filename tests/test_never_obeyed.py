"""Tests for a rule whose translation can never be obeyed: it is read again (formalize._judge, _read_again).

No LLM, no GPU: the LLM is a stand-in with fixed answers.
"""

from speccheck.formalize import FACTS_SYSTEM, FORMALIZE_SYSTEM, READ_AGAIN, READ_SYSTEM, _judge, formalize
from speccheck.logic import Vocabulary
from speccheck.probe import OUTCOMES_SYSTEM, READINGS_SYSTEM

ALARM = "WHEN the door opens THEN the alarm sounds"
CLOSED = "WHEN the door opens THEN the window was closed at the start of the day"


def symbol(name: str, event: bool = False) -> dict:
    return {"name": name, "sort": "Bool", "values": [], "description": f"about {name}", "event": event}


FIRST_READ = {"rules": [{"id": "R1", "text": ALARM, "trigger": "door_opened"},
                        {"id": "R2", "text": CLOSED, "trigger": "door_opened"}],
              # No symbol for the window.
              "symbols": [symbol("door_opened", event=True), symbol("alarm_sounds")]}
SECOND_READ = {"rules": [{"id": "R2", "text": CLOSED, "trigger": ""}], "symbols": [symbol("window_was_closed")]}


def translation(consequent: str) -> dict:
    return {"reading": "", "antecedent": "door_opened", "consequent": consequent}


class FakeLLM:
    """Stands in for llm.LLM. Without a symbol for the window, R2 is written as "=> false".

    window  the eight translations of R2 once the list has a symbol for the window
    """

    def __init__(self, window: str):
        self.window, self.calls = window, []

    def ask(self, system, user, schema, samples=1, temperature=0.0, max_tokens=4096):
        if system.startswith(READ_SYSTEM):
            self.calls.append("read again" if system.endswith(READ_AGAIN) else "read")
            return [SECOND_READ] if system.endswith(READ_AGAIN) else [FIRST_READ]
        if system.startswith(FORMALIZE_SYSTEM):
            rule_id = user.split("Requirement ")[1].split(":")[0]
            self.calls.append(f"{'translate' if system == FORMALIZE_SYSTEM else 'restate'} {rule_id}")
            if rule_id == "R1":
                return [translation("alarm_sounds")] * samples
            if system != FORMALIZE_SYSTEM:  # formalize._links: R2 in the words of the other rules says nothing of them
                return [translation("true")] * samples
            return [translation(self.window if "window_was_closed" in user else "false")] * samples
        if system == FACTS_SYSTEM:
            return [{"facts": []}] * samples
        if system == READINGS_SYSTEM:
            return [{"readings": []}]
        assert system == OUTCOMES_SYSTEM
        return [{"reason": "", "answer": "possible", "fact": ""}] * samples


def rule(formal: dict, rule_id: str) -> dict:
    return next(r for r in formal["rules"] if r["id"] == rule_id)


def test_a_translation_that_can_never_be_obeyed_is_marked_and_not_rejected():
    vocab = Vocabulary([symbol("door_opened"), symbol("crate_loaded")])
    judged = _judge(vocab, [translation("false")] * 8)
    assert (judged["status"], judged["never_obeyed"]) == ("accepted", True)
    # One symbol for two things: "crate c1 is loaded AND crate c2 is not loaded".
    assert _judge(vocab, [translation("(and crate_loaded (not crate_loaded))")] * 8)["never_obeyed"]
    assert "never_obeyed" not in _judge(vocab, [translation("crate_loaded")] * 8)
    # A rule that never applies is not such a rule, and one that demands nothing is "empty" (test_empty.py).
    never = {"reading": "", "antecedent": "(and door_opened (not door_opened))", "consequent": "false"}
    assert "never_obeyed" not in _judge(vocab, [never] * 8)
    assert _judge(vocab, [translation("true")] * 8)["empty"]


def test_such_a_rule_is_read_again_and_takes_a_translation_that_can_be_obeyed():
    llm = FakeLLM(window="window_was_closed")
    formal = formalize(llm, "the document")
    assert llm.calls.count("read again") == 1 and llm.calls.count("translate R2") == 2
    assert formal["reread"] == {"rules": ["R2"], "symbols": ["window_was_closed"], "never_obeyed": ["R2"]}
    closed = rule(formal, "R2")
    assert (closed["status"], closed["consequent"], closed["reread"]) == ("accepted", "window_was_closed", True)
    assert "never_obeyed" not in closed and "reread" not in rule(formal, "R1")


def test_it_stays_as_it_was_if_the_new_translation_cannot_be_obeyed_either():
    llm = FakeLLM(window="(and window_was_closed (not window_was_closed))")
    formal = formalize(llm, "the document")
    closed = rule(formal, "R2")
    assert (closed["status"], closed["consequent"], closed["never_obeyed"]) == ("accepted", "false", True)
    assert "reread" not in closed and formal["reread"] == {"rules": ["R2"], "symbols": [], "never_obeyed": ["R2"]}
    assert [s["name"] for s in formal["symbols"]] == ["door_opened", "alarm_sounds"]
