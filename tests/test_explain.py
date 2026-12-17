"""Tests for stage 3 (explain.py): the wording of the findings, the judge of the scenarios, and what the
report says of a finding that is marked doubtful. No LLM, no GPU: the LLM is a stand-in.
"""

import re

import pytest

from speccheck.checks import DOUBTS, is_doubtful
from speccheck.explain import (EXPLAIN_SYSTEM, JUDGE_SYSTEM, MAX_SCENARIOS, MIN_SURPRISE, evidence, explain, judge,
                               render)

from shared import formal_model

ALARM = {"id": "R1", "antecedent": "door_opened", "consequent": "alarm_sounds",
         "text": "WHEN the door opens THEN the alarm sounds"}
SILENT = {"id": "R2", "antecedent": "night", "consequent": "(not alarm_sounds)",
          "text": "WHILE it is night THE alarm stays silent"}
HOUSE = formal_model(("door_opened", "window_opened", "night", "alarm_sounds"), [ALARM, SILENT],
                     facts=["(not (and door_opened night))"], events=("door_opened", "window_opened"))
CLASH = {"type": "conflict", "rules": ["R1", "R2"], "when": {"door_opened": True, "night": True}}


class Wording:
    """Stands in for llm.LLM: a finding is worded with the first rule that its fact sheet names, and a scenario
    gets the score that `surprise` gives that rule. About a rule in `silent` it gives no answer."""

    def __init__(self, surprise: dict | None = None, silent: tuple = ()):
        self.surprise, self.silent, self.prompts = surprise or {}, silent, {}

    def ask(self, system, user, schema, samples=1, temperature=0.0, max_tokens=4096):
        assert system in (EXPLAIN_SYSTEM, JUDGE_SYSTEM)
        sheet = user.split("\n\nFinding:\n" if system == EXPLAIN_SYSTEM else "\n\nConsequence:\n")[1]
        about = re.search(r"\bR\d+\b", sheet).group()
        self.prompts[about] = user
        if about in self.silent:
            return []
        worded = {"situation": "as proven", "title": f"About {about}", "explanation": f"What {about} leads to.",
                  "option_a": "Leave it.", "option_b": "Change it."}
        return [worded if system == EXPLAIN_SYSTEM else {**worded, "surprise": self.surprise[about]}]


def test_each_finding_is_worded_with_the_requirements_of_its_own_part():
    # A project checked in parts: the second finding is written in the second model.
    stock = {"id": "R8", "antecedent": "goods_arrive", "consequent": "stock_up", "text": "text of R8"}
    depot = formal_model(("goods_arrive", "stock_up"), [stock, {**stock, "id": "R9", "consequent": "(not stock_up)",
                                                                "text": "text of R9"}])
    other = {"type": "conflict", "rules": ["R8", "R9"], "when": {"goods_arrive": True}, "model": 1}
    llm = Wording()
    first, second = explain(llm, [CLASH, other], [HOUSE, depot])
    assert (first["title"], second["title"]) == ("About R1", "About R8") and second["rules"] == ["R8", "R9"]
    assert second["option_b"] == "Change it."
    assert llm.prompts["R8"] == f"Requirements:\nR8: text of R8\nR9: text of R9\n\nFinding:\n{evidence(other, depot)}"
    assert "R1: WHEN the door opens THEN the alarm sounds" in llm.prompts["R1"] and "R8" not in llm.prompts["R1"]
    report = render([first, second], [HOUSE, depot], "two parts", parts=True)
    assert ("## 2. Conflict: About R8\n\nWhat R8 leads to.\n\n"
            "- **A) Keep as-is:** Leave it.\n- **B) Change:** Change it.") in report


def test_a_finding_that_the_model_does_not_word_is_still_reported():
    (unworded,) = explain(Wording(silent=("R1",)), [CLASH], [HOUSE])
    assert unworded == CLASH
    report = render([unworded], [HOUSE], "house")
    assert "\n## 1. Conflict\n\n*Proven:* Requirements R1, R2 cannot all be obeyed in this situation:" in report
    assert "Keep as-is" not in report


def test_only_the_most_surprising_scenarios_are_shown():
    scores = {"R1": 1, "R2": 3, "R3": 2, "R4": 3, "R5": 2}
    rules = [{"id": rule_id, "antecedent": "door_opened", "consequent": "alarm_sounds", "text": f"text of {rule_id}"}
             for rule_id in (*scores, "R6")]
    model = formal_model(("door_opened", "alarm_sounds"), rules)
    scenarios = [{"type": "scenario", "verdict": "accepted", "rules": [rule["id"]],
                  "when": {"door_opened": False, "alarm_sounds": True}} for rule in rules]
    llm = Wording(surprise=scores, silent=("R6",))
    document = "# The house\n\nThe alarm protects the house."
    assert (MIN_SURPRISE, MAX_SCENARIOS) == (2, 3)
    # Four are surprising enough: the first three of them are shown, the most surprising first.
    shown = judge(llm, scenarios, [model], document)
    assert [(scenario["rules"], scenario["surprise"]) for scenario in shown] == [(["R2"], 3), (["R4"], 3), (["R3"], 2)]
    assert shown[0]["title"] == "About R2"
    # Not shown: R1, which is scored 1, and R6, about which the model gave no answer.
    few = judge(llm, [scenarios[0], scenarios[2], scenarios[5]], [model], document)
    assert [scenario["rules"] for scenario in few] == [["R3"]]
    # The judge is shown the document itself, for the goal that it states.
    assert llm.prompts["R2"].startswith(f"Document:\n{document}\n\nRequirements:\nR1: text of R1")
    assert "## 1. Scenario, allowed: About R2" in render(shown, [model], "house")


# For each mark of checks.DOUBTS: a value as the checks write it, and what the fact sheet then says.
DOUBTFUL = {
    "doubted_by": (["F1"], "these assumed facts say that this situation cannot happen, so the conflict may be a false "
                           "alarm:\n- F1: (not (and door_opened night))"),
    "simultaneous_events": (["door_opened", "window_opened"],
                            "needs these events to happen at the same moment: door_opened, window_opened."),
    "beyond_example": (["R2"], "But R2 is an example, one concrete case, and what it describes does not make the other "
                               "requirement(s) apply"),
    "different_things": ({"answers": "8/8", "about": {"R1": "the door", "R2": "the night"}},
                         "they speak of two different things (8/8 answers): R1 about the door; R2 about the night."),
    "apart_in_words": ({"answers": "7/8", "said": "the alarm of R2 is another alarm"},
                       "the model says that they do not (7/8 answers): the alarm of R2 is another alarm"),
}


@pytest.mark.parametrize("mark", sorted(DOUBTFUL))
def test_the_report_says_why_a_conflict_is_doubtful(mark):
    assert set(DOUBTFUL) == set(DOUBTS)  # a mark that is new in checks.DOUBTS needs its line above
    value, reason = DOUBTFUL[mark]
    conflict = {**CLASH, mark: value}
    assert is_doubtful(conflict) and not is_doubtful(CLASH)
    sheet = evidence(conflict, HOUSE)
    assert reason in sheet and "the conflict may be a false alarm" in sheet
    report = render([conflict, CLASH], [HOUSE], "house")
    assert f"\n## 1. Conflict (doubtful: {DOUBTS[mark]})\n" in report and "\n## 2. Conflict\n" in report
    assert "2 requirements analysed: 2 conflict(s) (1 doubtful), 0 gap(s), 0 ambiguity(ies)." in report


def test_a_gap_that_the_assumed_facts_rule_out_is_doubtful_too():
    gap = {"type": "gap", "when": {"door_opened": True, "night": True}, "doubted_by": ["F1"]}
    assert ("these assumed facts say that this situation cannot happen, so the gap may be a false alarm:"
            "\n- F1: (not (and door_opened night))") in evidence(gap, HOUSE)
    report = render([gap], [HOUSE], "house")
    assert "0 conflict(s), 1 gap(s) (1 doubtful)" in report
    assert f"## 1. Gap (doubtful: {DOUBTS['doubted_by']})" in report
