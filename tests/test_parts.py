"""Tests for numbers that don't fit.

The conflict search tries the ends of a number that the conditions leave open
(checks._Screen.end_that_clashes), and probe.ask_part_of_count asks whether one count is a part of another.
No LLM, no GPU: the LLM is a stand-in with fixed answers.
"""

from speccheck.checks import Switches, analyze
from speccheck.explain import evidence
from speccheck.logic import Vocabulary
from speccheck.probe import PARTS_SYSTEM, ask_part_of_count

from shared import Counting, symbols

NUMBERS = {"n": "The number of trays that the request names.",
           "waterings": "The number of calls of water_tray that succeeded in the run.",
           "handovers": "The number of times the work was handed over to the soil checker in the run.",
           "steps": "The number of steps of the run, tool calls and hand-overs together.",
           "max_steps": "The configured largest number of steps of a run.",
           "vents": "The number of calls of open_vent that succeeded in the run."}
FLAGS = ("checked_request", "watered", "configuration_checked", "airing_request", "vent_opened")

BUDGET = {"id": "R2", "antecedent": "watered", "consequent": "(<= steps max_steps)",
          "text": "WHEN a call of water_tray succeeds in a run THEN the steps of the run are at most greenhouse.max_steps"}
SETTING = {"id": "R3", "antecedent": "configuration_checked", "consequent": "(= max_steps 40)",
           "text": "WHEN the configuration is checked THEN greenhouse.max_steps is the integer 40"}
CAP = {"id": "R4", "antecedent": "vent_opened", "consequent": "(<= vents 10)",
       "text": "WHEN a call of open_vent succeeds in a run THEN open_vent succeeds at most 10 times in that run"}


def batch(most: int) -> dict:
    return {"id": "R7", "antecedent": f"(and checked_request (>= n 1) (<= n {most}))",
            "consequent": "(and (= waterings n) (= handovers n))",
            "text": f"WHEN ina sends a checked request for the first n trays, for any n from 1 to {most} "
                    "THEN water_tray succeeds n times AND the work is handed over to the soil checker n times"}


def airing(most: int) -> dict:
    return {"id": "R8", "antecedent": f"(and airing_request (>= n 1) (<= n {most}))", "consequent": "(= vents n)",
            "text": f"WHEN ina asks to open the first n vents, for any n from 1 to {most} THEN open_vent succeeds n times"}


def formal(rules: list[dict], facts: list[dict] = ()) -> dict:
    return {"symbols": [{"name": name, "sort": "Int", "values": [], "description": text, "event": False}
                        for name, text in NUMBERS.items()] + symbols(*FLAGS),
            "background": list(facts), "situation": "run",
            "rules": [{"status": "accepted", **rule} for rule in rules]}


TOTAL = {"id": "F1", "text": "steps is at least waterings plus handovers", "support": "8/8",
         "formula": "(and (>= steps (+ waterings handovers)) (>= waterings 0) (>= handovers 0))"}


def conflicts(model: dict) -> list[dict]:
    return [finding for finding in analyze(model, use=Switches(readings=False)) if finding["type"] == "conflict"]


# ------------------------------------------------------- the ends of a range


def test_a_range_that_goes_past_a_cap_is_a_conflict_at_its_largest_value():
    """ "For any n from 1 to 25" clashes with "at most 10 times" at n = 25, though with n = 5 both can be obeyed."""
    model = formal([CAP, airing(25)])
    (found,) = conflicts(model)
    assert found["rules"] == ["R4", "R8"] and "facts" not in found
    assert found["at_end"] == {"symbol": "n", "value": 25, "end": "largest"} and found["when"]["n"] == 25
    assert "This is the largest value they allow, 25" in evidence(found, model)
    assert conflicts(formal([CAP, airing(10)])) == []  # a range that fits
    # The experiments can switch off the search at the ends.
    assert [f for f in analyze(model, use=Switches(readings=False, ends=False)) if f["type"] == "conflict"] == []


def test_a_number_with_no_end_is_not_tried():
    """ "At least 1" with no upper end isn't tried: there's no largest value, and with 1 the rules are obeyed."""
    no_end = {**airing(25), "antecedent": "(and airing_request (>= n 1))"}
    assert conflicts(formal([CAP, no_end])) == []
    # The smallest value is tried too: "from 1 to 12" against "at least 5 vents in a run".
    floor = {"id": "R9", "antecedent": "vent_opened", "consequent": "(>= vents 5)", "text": "at least 5 vents"}
    (found,) = conflicts(formal([floor, airing(12)]))
    assert found["rules"] == ["R9", "R8"] and found["at_end"] == {"symbol": "n", "value": 1, "end": "smallest"}


def test_two_counts_that_fit_alone_and_not_together_need_the_fact_about_the_total():
    """30 waterings and 30 hand-overs against 40 steps are a conflict of three rules once the total is known."""
    assert conflicts(formal([BUDGET, SETTING, batch(30)])) == []  # nothing links the three numbers
    (found,) = conflicts(formal([BUDGET, SETTING, batch(30)], [TOTAL]))
    assert found["rules"] == ["R2", "R3", "R7"] and found["facts"] == ["F1"]
    assert found["at_end"] == {"symbol": "n", "value": 30, "end": "largest"}
    assert conflicts(formal([BUDGET, SETTING, batch(15)], [TOTAL])) == []  # 30 steps fit in 40


# ------------------------------------------------------------------- probe.ask_part_of_count


class FakeLLM:
    """A stand-in for llm.LLM that answers by the two numbers in the question.

    For a pair in `agreeing`, only that many answers give the pair's answer, and the rest say "other".
    """

    def __init__(self, answers: dict, agreeing: dict | None = None):
        self.answers, self.agreeing, self.prompts = answers, agreeing or {}, []

    def ask(self, system, user, schema, samples=1, temperature=0.0):
        assert system.startswith(PARTS_SYSTEM.split("ONE snapshot")[0])
        self.prompts.append(user)
        a = user.split("Number A: ")[1].split("\n")[0]
        b = user.split("Number B: ")[1].split("\n")[0]
        answer = self.answers.get((a, b), "other")
        agree = self.agreeing.get((a, b), samples)  # how many of the answers say `answer`
        reply = {"a_counts": f"what {a} counts", "b_counts": f"what {b} counts"}
        return [{**reply, "answer": answer}] * agree + [{**reply, "answer": "other"}] * (samples - agree)


ANSWERS = {("waterings", "steps"): "a_in_b", ("handovers", "steps"): "a_in_b", ("waterings", "handovers"): "apart"}


def test_a_total_and_its_parts_become_one_assumed_fact():
    model = formal([BUDGET, SETTING, batch(30)])
    llm = FakeLLM(ANSWERS)
    ask_part_of_count(llm, model, Vocabulary(model["symbols"]), 0.7)
    # Each pair of the whole numbers that the rules use is asked about once: n, waterings, handovers, steps, max_steps.
    assert len(llm.prompts) == 10 and "vents" not in "".join(llm.prompts)
    assert "Number A: waterings\nThe number of calls of water_tray that succeeded in the run." in llm.prompts[4]
    (fact,) = model["background"]
    assert fact["formula"] == "(and (>= steps (+ waterings handovers)) (>= waterings 0) (>= handovers 0))"
    assert fact["about"] == "parts" and fact["numbers"] == ["steps", "waterings", "handovers"] and fact["support"] == "8/8"
    pair = next(pair for pair in model["part_pairs"] if pair["numbers"] == ["waterings", "steps"])
    assert pair["answers"] == {"a_in_b": 8, "b_in_a": 0, "apart": 0, "other": 0}
    (found,) = conflicts(model)
    assert found["rules"] == ["R2", "R3", "R7"] and found["facts"] == [fact["id"]]
    assert "A total and its parts: steps is at least waterings plus handovers." in evidence(found, model)


def test_a_fact_has_the_votes_of_its_weakest_part():
    """10 of 16 answers for one part and 9 of 16 for the other give the fact 9/16, though as text "10/16" comes first."""
    model = formal([BUDGET, SETTING, batch(30)])
    llm = FakeLLM(ANSWERS, agreeing={("waterings", "steps"): 10, ("handovers", "steps"): 9})
    ask_part_of_count(llm, model, Vocabulary(model["symbols"]), 0.7, samples=16)
    (fact,) = model["background"]
    assert fact["numbers"] == ["steps", "waterings", "handovers"] and fact["support"] == "9/16"


def test_parts_that_are_not_called_apart_are_not_added_up():
    """Without "nothing is counted by both", each part gives a fact of its own, and 30 steps fit in 40."""
    model = formal([BUDGET, SETTING, batch(30)])
    ask_part_of_count(FakeLLM({key: answer for key, answer in ANSWERS.items() if answer != "apart"}), model,
          Vocabulary(model["symbols"]), 0.7)
    assert [fact["formula"] for fact in model["background"]] == [
        "(and (>= steps waterings) (>= waterings 0))", "(and (>= steps handovers) (>= handovers 0))"]
    assert conflicts(model) == []


def test_a_setting_counts_nothing_and_a_rejected_rule_takes_no_part():
    model = formal([BUDGET, SETTING, {**batch(30), "status": "rejected"}])
    llm = FakeLLM({})
    ask_part_of_count(llm, model, Vocabulary(model["symbols"]), 0.7)
    assert len(llm.prompts) == 1 and model["background"] == []  # only steps and max_steps, answered "other"


def test_two_numbers_draw_as_many_answers_as_are_set():
    model, llm = formal([BUDGET, SETTING, batch(30)]), Counting(FakeLLM(ANSWERS))
    ask_part_of_count(llm, model, Vocabulary(model["symbols"]), 0.7, samples=4)
    assert [count for _, count in llm.drawn] == [4] * 10
