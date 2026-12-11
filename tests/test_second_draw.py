"""Tests for the second draw: a rule left out because its translations split is translated
eight times more (formalize._second_draw, undo_second_draw). No LLM, no GPU.
"""

from speccheck.checks import analyze
from speccheck.formalize import FACTS_SYSTEM, FORMALIZE_SYSTEM, READ_SYSTEM, formalize, undo_second_draw
from speccheck.probe import APPLIES_SYSTEM, CONDITIONS_SYSTEM, OUTCOMES_SYSTEM, READINGS_SYSTEM, WORDS_SYSTEM

ALARM = "WHEN the door opens THEN the alarm sounds"
QUIET = "WHEN the door opens at night THEN the alarm is silent"


def symbol(name: str, event: bool = False) -> dict:
    return {"name": name, "sort": "Bool", "values": [], "description": f"about {name}", "event": event}


READ = {"rules": [{"id": "R1", "text": ALARM, "trigger": "door_opened"},
                  {"id": "R2", "text": QUIET, "trigger": "door_opened"}],
        "symbols": [symbol("door_opened", event=True), symbol("night"), symbol("alarm_sounds")]}


def translation(consequent: str) -> dict:
    return {"reading": "", "antecedent": "(and door_opened night)", "consequent": consequent}


SPLIT = [translation("(not alarm_sounds)")] * 3 + [translation("night")] * 3 + [translation("(not night)")] * 2
AGREED = [translation("(not alarm_sounds)")] * 7 + [translation("night")]


class FakeLLM:
    """Stands in for llm.LLM. R1 is always "door_opened => alarm_sounds". R2's first eight
    translations split 3, 3 and 2; the next eight are `second`."""

    def __init__(self, second: list[dict]):
        self.second, self.calls = second, []

    def ask(self, system, user, schema, samples=1, temperature=0.0, max_tokens=4096):
        if system.startswith(READ_SYSTEM):
            return [READ]
        if system.startswith(FORMALIZE_SYSTEM):
            rule_id = user.split("Requirement ")[1].split(":")[0]
            self.calls.append(("translate" if system == FORMALIZE_SYSTEM else "restate", rule_id))
            if rule_id == "R1":
                return [{"reading": "", "antecedent": "door_opened", "consequent": "alarm_sounds"}] * samples
            if system != FORMALIZE_SYSTEM:  # step 5: R2 in the words of R1
                return [translation("(not alarm_sounds)")] * samples
            return SPLIT if self.calls.count(("translate", "R2")) == 1 else self.second
        if system == FACTS_SYSTEM:
            return [{"facts": []}] * samples
        if system == READINGS_SYSTEM:
            self.calls.append(("readings", user.split("Requirement ")[1].split(":")[0]))
            return [{"readings": []}]
        if system == CONDITIONS_SYSTEM:
            return [{"reason": "", "answer": "possible", "fact": ""}] * samples
        if system == APPLIES_SYSTEM:
            return [{"reason": "", "answer": "no", "fact": ""}] * samples
        if system == WORDS_SYSTEM:
            self.calls.append(("words", user))
            return [{"a_says": "", "b_says": "", "together": "", "answer": "clash"}] * samples
        assert system == OUTCOMES_SYSTEM
        return [{"reason": "", "answer": "impossible", "fact": ""}] * samples


def rule(formal: dict, rule_id: str) -> dict:
    return next(r for r in formal["rules"] if r["id"] == rule_id)


def test_a_rule_whose_translations_split_takes_eight_more_that_agree():
    llm = FakeLLM(second=AGREED)
    formal = formalize(llm, "the document")
    assert llm.calls.count(("translate", "R2")) == 2 and llm.calls.count(("translate", "R1")) == 1
    quiet = rule(formal, "R2")
    assert (quiet["status"], quiet["consequent"], quiet["second_draw"]) == ("accepted", "(not alarm_sounds)", [3, 3, 2])
    assert formal["second_draw"]["asked"] == {"R2": [7, 1]}
    assert formal["second_draw"]["taken"]["R2"]["status"] == "rejected"
    # Steps 5 and 6 were made for R2 then: the other reading, and the conflict with R1.
    assert ("readings", "R2") in llm.calls and any(which == "words" for which, _ in llm.calls)
    conflict = next(f for f in analyze(formal) if f["type"] == "conflict")
    assert conflict["rules"] == ["R1", "R2"]


def test_it_stays_out_if_the_new_eight_split_too_and_the_model_is_as_without_the_draw():
    without = formalize(FakeLLM(second=SPLIT), "the document")
    assert rule(without, "R2")["status"] == "rejected" and "second_draw" not in rule(without, "R2")
    assert without["second_draw"]["asked"] == {"R2": [3, 3, 2]} and "taken" not in without["second_draw"]
    # What the draw added is taken away again exactly: the model before the draw is the one
    # whose draw took nothing.
    taken = formalize(FakeLLM(second=AGREED), "the document")
    before = {key: value for key, value in without.items() if key != "second_draw"}
    assert undo_second_draw(taken) == before
    assert not [f for f in analyze(before) if f["type"] == "conflict"]


def test_the_answers_of_both_draws_are_kept_for_the_experiments():
    formal = formalize(FakeLLM(second=AGREED), "the document", keep_samples=True)
    quiet = rule(formal, "R2")
    assert quiet["samples"] == AGREED and quiet["first_draw_samples"] == SPLIT
    formal = formalize(FakeLLM(second=SPLIT), "the document", keep_samples=True)
    assert rule(formal, "R2")["second_draw_samples"] == SPLIT
