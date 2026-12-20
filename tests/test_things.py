"""Tests for probe.ask_same_thing: in a spec about runs, do two rules that clash speak of the same thing?

No LLM, no GPU: the LLM is a stand-in with fixed answers.
"""

from speccheck.checks import Switches, analyze, is_doubtful
from speccheck.explain import evidence, render
from speccheck.logic import Vocabulary
from speccheck.probe import THINGS_SYSTEM, _thing_pairs, ask_same_thing

from shared import Counting, symbols

NAMES = ("ask_chief_made", "open_shift_made", "night_run", "agent_is_ramp_agent", "agent_is_night_agent",
         "agent_is_relief_agent")
# What probe.ask_demands_together says about the symbols: "the agent making the call" is one agent.
ONE_AGENT = ["(not (and agent_is_ramp_agent agent_is_night_agent))", "(not (and agent_is_ramp_agent agent_is_relief_agent))"]

RAMP = {"id": "R3", "antecedent": "ask_chief_made", "consequent": "agent_is_ramp_agent",
        "text": "WHEN a call of ask_ramp_chief is made THEN the agent making it is the ramp agent"}
NIGHT = {"id": "R33", "antecedent": "open_shift_made", "consequent": "agent_is_night_agent",
         "text": "WHEN a call of open_night_shift is made THEN the agent making it is the night agent"}
# The same call as R3, in one kind of run: a real conflict with R3.
RELIEF = {"id": "R34", "antecedent": "(and ask_chief_made night_run)", "consequent": "agent_is_relief_agent",
          "text": "WHEN a call of ask_ramp_chief is made in a night run THEN the agent making it is the relief agent"}


def formal(rules: list[dict], situation: str | None = "run") -> dict:
    return {**({"situation": situation} if situation else {}),
            "symbols": symbols(*NAMES),
            "background": [{"id": f"F{n}", "text": "", "formula": fact} for n, fact in enumerate(ONE_AGENT, start=1)],
            "rules": [{"status": "accepted", **rule} for rule in rules]}


class FakeLLM:
    """A stand-in for llm.LLM whose every answer is `answer`."""

    def __init__(self, answer: str):
        self.answer, self.prompts = answer, []

    def ask(self, system, user, schema, samples=1, temperature=0.0):
        assert system == THINGS_SYSTEM
        self.prompts.append(user)
        return [{"a_about": "who makes a call of ask_ramp_chief", "b_about": "who makes a call of open_night_shift",
                 "answer": self.answer}] * samples


def conflicts(model: dict, **options) -> list[dict]:
    return [f for f in analyze(model, use=Switches(**options)) if f["type"] == "conflict"]


def test_two_rules_about_two_calls_are_asked_about_and_their_conflict_is_doubtful():
    model = formal([RAMP, NIGHT])
    (conflict,) = conflicts(model)
    assert conflict["rules"] == ["R3", "R33"] and not is_doubtful(conflict)  # "the agent" is one fact about the run
    llm = FakeLLM("different")
    ask_same_thing(llm, model, Vocabulary(model["symbols"]), temperature=0.7)
    assert llm.prompts == [f"Requirement A:\n{RAMP['text']}\n\nRequirement B:\n{NIGHT['text']}"]
    assert model["thing_pairs"] == [{"rules": ["R3", "R33"], "answers": {"same": 0, "different": 8, "unclear": 0},
                                     "about": ["who makes a call of ask_ramp_chief", "who makes a call of open_night_shift"]}]
    (conflict,) = conflicts(model)
    assert is_doubtful(conflict) and conflict["different_things"]["answers"] == "8/8"
    assert ("they speak of two different things (8/8 answers): R3 about who makes a call of ask_ramp_chief; "
            "R33 about who makes a call of open_night_shift.") in evidence(conflict, model)
    assert "doubtful: the two requirements speak of two different things" in render([conflict], [model], "t")
    # Without the answers of probe.ask_same_thing.
    (conflict,) = conflicts(model, things=False)
    assert not is_doubtful(conflict)


def test_answers_that_say_the_same_thing_leave_the_conflict_as_it_is():
    model = formal([RAMP, NIGHT])
    ask_same_thing(FakeLLM("same"), model, Vocabulary(model["symbols"]), temperature=0.7)
    (conflict,) = conflicts(model)
    assert not is_doubtful(conflict) and "different_things" not in conflict


def test_a_rule_and_a_special_case_of_it_are_not_asked_about():
    model = formal([RAMP, RELIEF])
    assert _thing_pairs(Vocabulary(model["symbols"]), model) == []  # one call: the conflict is real
    llm = FakeLLM("different")
    ask_same_thing(llm, model, Vocabulary(model["symbols"]), temperature=0.7)
    assert llm.prompts == [] and model["thing_pairs"] == []
    (conflict,) = conflicts(model)
    assert conflict["rules"] == ["R3", "R34"] and not is_doubtful(conflict)


def test_only_a_spec_about_runs_is_asked_and_for_a_change_only_pairs_with_its_rules():
    model = formal([RAMP, NIGHT], situation=None)
    llm = FakeLLM("different")
    ask_same_thing(llm, model, Vocabulary(model["symbols"]), temperature=0.7)
    assert llm.prompts == [] and "thing_pairs" not in model
    model = formal([RAMP, NIGHT])
    ask_same_thing(llm, model, Vocabulary(model["symbols"]), temperature=0.7, first={"R99"})
    assert llm.prompts == [] and model["thing_pairs"] == []
    ask_same_thing(llm, model, Vocabulary(model["symbols"]), temperature=0.7, first={"R33"})
    assert len(llm.prompts) == 1 and [pair["rules"] for pair in model["thing_pairs"]] == [["R3", "R33"]]


def test_a_pair_draws_as_many_answers_as_are_set():
    model, llm = formal([RAMP, NIGHT]), Counting(FakeLLM("same"))
    ask_same_thing(llm, model, Vocabulary(model["symbols"]), temperature=0.7, samples=4)
    assert [count for _, count in llm.drawn] == [4]
