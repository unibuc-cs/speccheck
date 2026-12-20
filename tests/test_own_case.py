"""Tests for checks._mark_examples: an example contradicts a rule only in its own case. No LLM, no GPU.

A conflict with an example counts as it is only if the example's own case
makes the other rules apply, and can't hold while those rules are obeyed
(the second test, `own_case`).
"""

from speccheck.checks import Switches, analyze, is_doubtful
from speccheck.explain import evidence

from shared import marked, symbols


def model(rules: list[dict], examples: tuple, facts: tuple = ()) -> dict:
    """Return a formal model about parcels in a whole run, with the rules named in `examples` marked as examples."""
    formal = {"situation": "run",
              "symbols": symbols("ship_called", "ship_succeeded", "ship_refused", "asks_lost_parcel", "asks_held_parcel",
                                 "record_written"),
              "background": [{"id": f"F{n}", "text": "", "formula": fact} for n, fact in enumerate(facts, start=1)],
              "rules": [{"status": "accepted", "text": "", **rule} for rule in rules]}
    return marked(formal, examples)


def conflicts(findings):
    return [f for f in findings if f["type"] == "conflict"]


# "WHEN any call of ship_parcel is made THEN it never succeeds for a parcel that is on hold", with the
# restriction lost in translation, and "WHEN a call of ship_parcel succeeds THEN one record is written".
NEVER = {"id": "R6", "antecedent": "ship_called", "consequent": "(not ship_succeeded)"}
RECORD = {"id": "R7", "antecedent": "ship_succeeded", "consequent": "record_written"}
# "WHEN dana asks to ship parcel k9, which the depot cannot find THEN ship_parcel is refused".
REFUSED = {"id": "R11", "antecedent": "asks_lost_parcel", "consequent": "ship_refused"}
# A fact from probe.ask_demand_meets_condition: where R11 is obeyed, ship_parcel was called.
CALLED = "(=> (and asks_lost_parcel ship_refused) ship_called)"


def test_an_example_that_can_be_obeyed_with_the_rule_in_its_own_case_does_not_describe_the_conflict():
    formal = model([NEVER, RECORD, REFUSED], examples=("R11",), facts=(CALLED,))
    (conflict,) = conflicts(analyze(formal))
    # Found in a run where ship_parcel succeeded: that's the condition of R7, and nothing R11 says.
    assert conflict["rules"] == ["R6", "R11"] and conflict["facts"] == ["F1"]
    assert conflict["beyond_example"] == ["R11"] and is_doubtful(conflict)
    assert "or can be the case with them obeyed" in evidence(conflict, formal)
    # Without the second test, it's enough that the example's case makes R6 apply.
    (conflict,) = conflicts(analyze(formal, use=Switches(own_case=False)))
    assert not is_doubtful(conflict)
    # Read as a rule for all cases, R11 clashes with R6 wherever a call succeeds.
    (conflict,) = conflicts(analyze(model([NEVER, RECORD, REFUSED], examples=(), facts=(CALLED,))))
    assert not is_doubtful(conflict)


def test_an_example_that_breaks_the_rule_by_what_it_demands_itself_is_a_conflict():
    # "WHEN dana sends a rush request for parcel k4, which is on hold THEN ship_parcel succeeds once".
    succeeds = {"id": "R12", "antecedent": "asks_held_parcel", "consequent": "ship_succeeded"}
    called = "(=> (and asks_held_parcel ship_succeeded) ship_called)"
    (conflict,) = conflicts(analyze(model([NEVER, RECORD, succeeds], examples=("R12",), facts=(called,))))
    assert conflict["rules"] == ["R6", "R12"] and not is_doubtful(conflict)
