"""Tests for the formal layer (logic.py and checks.py). No LLM, no GPU.

We write the formalizations here by hand, so these tests check the solver
logic alone: given a correct formal.json, do the right findings come out?
The vote on sampled domain facts (formalize.py) is tested the same way, with
hand-written "LLM answers".
"""

import json
from pathlib import Path

import pytest

from speccheck.checks import _families, _Screen, analyze, find_gaps, find_scenarios
from speccheck.formalize import _agreed_facts, _links, _symbols_to_hide
from speccheck.logic import Vocabulary

from shared import symbols


def test_order_spec_reproduces_the_kiro_findings():
    """The order example gives exactly the three findings of the Kiro blog."""
    formal = json.loads((Path(__file__).parent / "order_formal.json").read_text())

    assert analyze(formal) == [
        # R2 demands a backorder, R3 forbids all backorders.
        {"type": "conflict", "rules": ["R2", "R3"],
         "when": {"order_submitted": True, "inventory_available": False}},
        # Resubmitting a canceled-and-refunded order: R1 says fulfill, R5 says don't.
        {"type": "conflict", "rules": ["R1", "R5"],
         "when": {"order_submitted": True, "inventory_available": True,
                  "canceled_and_refunded": True}},
        # Nothing happens and the order isn't canceled-and-refunded: no rule fires.
        # inventory_available is missing because its value doesn't matter here.
        {"type": "gap",
         "when": {"order_submitted": False, "order_canceled": False,
                  "canceled_and_refunded": False}},
    ]


def test_numbers_and_enums_work_too():
    """Int and Enum symbols work too, in a different domain with a conflict between two rules."""
    formal = {
        "symbols": [
            {"name": "temperature", "sort": "Int", "values": [], "description": "room temperature in C"},
            {"name": "window_open", "sort": "Bool", "values": [], "description": "a window is open"},
            {"name": "mode", "sort": "Enum", "values": ["off", "cooling"], "description": "what the unit does"},
        ],
        "rules": [
            {"id": "T1", "antecedent": "(> temperature 30)", "consequent": "(= mode cooling)"},
            {"id": "T2", "antecedent": "window_open", "consequent": "(= mode off)"},
        ],
    }
    findings = analyze(formal)
    conflicts = [f for f in findings if f["type"] == "conflict"]
    gaps = [f for f in findings if f["type"] == "gap"]

    # Neither rule is wrong alone. They clash only when both fire (hot + window open).
    assert [c["rules"] for c in conflicts] == [["T1", "T2"]]
    assert conflicts[0]["when"]["window_open"] is True
    assert conflicts[0]["when"]["temperature"] > 30
    # Cool room, window closed: nothing is specified.
    assert gaps and gaps[0]["when"]["window_open"] is False
    assert gaps[0]["when"]["temperature"] <= 30


def test_a_forbidden_situation_is_not_a_conflict():
    """A situation the spec forbids isn't reported as a conflict, and doesn't hide the real one.

    `locked` is a condition in A1 and a demand in A2/A3. Forcing
    "locked and admin" contradicts A3 alone: that's a situation the spec
    forbids, not a clash between rules. The real clash is between A2 and A3.
    """
    formal = {
        "symbols": symbols("locked", "admin", "failures", "access", numbers=("failures",)),
        "rules": [
            {"id": "A1", "antecedent": "locked", "consequent": "(not access)"},
            {"id": "A2", "antecedent": "(>= failures 5)", "consequent": "locked"},
            {"id": "A3", "antecedent": "admin", "consequent": "(not locked)"},
        ],
    }
    conflicts = [f for f in analyze(formal) if f["type"] == "conflict"]
    assert [c["rules"] for c in conflicts] == [["A2", "A3"]]


def test_a_consistent_and_complete_spec_has_no_findings():
    formal = {
        "symbols": symbols("door_open", "light_on"),
        "rules": [
            {"id": "L1", "antecedent": "door_open", "consequent": "light_on"},
            {"id": "L2", "antecedent": "(not door_open)", "consequent": "(not light_on)"},
        ],
    }
    assert analyze(formal) == []


def test_an_assumed_fact_reveals_a_clash_between_two_phrases():
    """Two rules that demand opposite things in different words (two symbols) clash once a fact links the symbols.

    The rules alone don't clash. With the domain fact they do, and the finding
    names the fact it depends on.
    """
    formal = {
        "symbols": symbols("deletion_confirmed", "record_removed", "record_retained"),
        "background": [],
        "rules": [
            {"id": "D1", "antecedent": "deletion_confirmed", "consequent": "record_removed"},
            {"id": "D2", "antecedent": "true", "consequent": "record_retained"},
        ],
    }
    assert [f for f in analyze(formal) if f["type"] == "conflict"] == []

    formal["background"] = [
        {"id": "F1", "text": "A record that is removed is not retained.",
         "formula": "(not (and record_removed record_retained))"},
    ]
    assert [f for f in analyze(formal) if f["type"] == "conflict"] == [
        {"type": "conflict", "rules": ["D1", "D2"], "facts": ["F1"],
         "when": {"deletion_confirmed": True}},
    ]


def test_assumed_facts_never_remove_a_finding():
    """Assumed facts may add findings, but they leave the ones proven without them alone.

    These are five facts that the LLM proposed for the order spec. The third
    isn't a real domain truth. Used as hard truths, they'd make the R1/R5
    conflict disappear. The findings are exactly the same as without any fact.
    """
    formal = json.loads((Path(__file__).parent / "order_formal.json").read_text())
    without_facts = analyze(formal)

    formal["background"] = [
        {"id": "F1", "text": "", "formula": "(=> canceled_and_refunded order_canceled)"},
        {"id": "F2", "text": "", "formula": "(=> canceled_and_refunded payments_refunded)"},
        {"id": "F3", "text": "", "formula": "(not (and order_fulfilled order_canceled))"},
        {"id": "F4", "text": "", "formula": "(not (and order_fulfilled order_backordered))"},
        {"id": "F5", "text": "", "formula": "(not (and order_canceled order_backordered))"},
    ]
    assert analyze(formal) == without_facts


def test_one_rule_against_a_fact_is_not_a_conflict():
    """A single rule that contradicts an assumed fact isn't reported.

    With one snapshot and no notion of time, "WHEN the door is open, close it"
    contradicts "a closed door is not open" by itself. That's an artefact of
    the model, not a defect of the spec.
    """
    formal = {
        "symbols": symbols("door_open", "door_closed"),
        "background": [
            {"id": "F1", "text": "", "formula": "(not (and door_open door_closed))"},
        ],
        "rules": [
            {"id": "C1", "antecedent": "door_open", "consequent": "door_closed"},
        ],
    }
    assert [f for f in analyze(formal) if f["type"] == "conflict"] == []


def test_fact_vote_keeps_what_most_samples_agree_on():
    """The vote on sampled domain facts counts a majority by logic, not by wording."""
    vocab = Vocabulary(symbols("open", "closed", "locked"))

    def answer(*formulas):
        return {"facts": [{"text": formula, "formula": formula} for formula in formulas]}

    answers = [
        answer("(not (and open closed))", "(=> locked closed)"),
        answer("(=> open (not closed))",            # the first fact in other words
               "(or open (not open))",              # true by logic alone: dropped
               "(=> closed unknown_symbol)"),       # unusable: ignored
        answer("(= open (not closed))"),            # stronger: implies the first fact
        answer(),                                   # an answer without facts
    ]
    kept = _agreed_facts(vocab, answers, asked=4)

    # "open and closed exclude each other" follows from 3 of the 4 answers.
    # "locked implies closed" (1 of 4) and "open = not closed" (1 of 4) have no majority.
    assert kept == [{"id": "F1", "text": "(=> open (not closed))",
                     "formula": "(=> open (not closed))", "support": "3/4"}]


def test_fact_vote_repairs_missing_outer_parentheses():
    """The vote reads ">= count 0" as "(>= count 0)", and still drops other slips."""
    vocab = Vocabulary(symbols("count", "open", numbers=("count",)))
    answers = [{"facts": [{"text": "never negative", "formula": formula}]}
               for formula in (">= count 0", ">= count 0", "(>= count 0)", "(!= count -1)")]

    assert _agreed_facts(vocab, answers, asked=4) == [
        {"id": "F1", "text": "never negative", "formula": "(>= count 0)", "support": "3/4"}]
    # Without the repair only one answer says it, so there's no majority.
    assert _agreed_facts(vocab, answers, asked=4, repair=False) == []
    # A bare symbol is already a formula and is left as it is.
    assert _agreed_facts(vocab, [{"facts": [{"text": "t", "formula": "open"}]}] * 2, asked=2) == [
        {"id": "F1", "text": "t", "formula": "open", "support": "2/2"}]


def test_bad_symbols_are_rejected():
    """Symbol lists that would silently distort the analysis are refused."""
    def symbol(name, sort, values=()):
        return {"name": name, "sort": sort, "values": list(values), "description": ""}

    for bad in [
        [symbol("state", "Enum", ["only_one"])],          # could never be anything else
        [symbol("x", "Bool"), symbol("x", "Int")],         # duplicate name
        [symbol("a", "Enum", ["on", "off"]), symbol("b", "Enum", ["on", "idle"])],  # shared member
        [symbol("not-an-identifier", "Bool")],
        [symbol("x", "String")],
    ]:
        with pytest.raises(ValueError):
            Vocabulary(bad)


def test_bad_formulas_are_rejected():
    """The parser refuses anything that isn't one boolean expression over known symbols."""
    vocab = Vocabulary(symbols("x"))
    for bad in ["(and x unknown_symbol)", "(+ 1 2)", "x) (assert (not x)", "(and x"]:
        with pytest.raises(ValueError):
            vocab.parse(bad)


def test_a_conflict_that_needs_three_rules_is_found():
    """A conflict that needs all three rules is found, though no single rule or pair of rules clashes."""
    formal = {
        "symbols": symbols("member", "weekend", "sale", "discount", "free_shipping"),
        "rules": [
            {"id": "P1", "antecedent": "member", "consequent": "discount"},
            {"id": "P2", "antecedent": "weekend", "consequent": "free_shipping"},
            {"id": "P3", "antecedent": "sale", "consequent": "(not (and discount free_shipping))"},
        ],
    }
    conflicts = [f for f in analyze(formal) if f["type"] == "conflict"]
    assert conflicts == [{"type": "conflict", "rules": ["P1", "P2", "P3"],
                          "when": {"member": True, "sale": True, "weekend": True}}]
    # With pairs only, it's missed.
    assert [f for f in analyze(formal, max_group=2) if f["type"] == "conflict"] == []


def test_scenarios_list_what_the_rules_allow_and_rule_out():
    """Scenarios list what the rules allow and rule out: `locked` is A1's condition, and A3 forbids it for admins."""
    formal = {
        "symbols": symbols("locked", "admin", "access"),
        "rules": [
            {"id": "A1", "antecedent": "locked", "consequent": "(not access)"},
            {"id": "A3", "antecedent": "admin", "consequent": "(not locked)"},
        ],
    }
    scenarios = find_scenarios(formal)
    # Allowed: access is denied although the account isn't locked (A1 doesn't apply).
    assert {"type": "scenario", "verdict": "accepted", "rules": ["A1"],
            "when": {"access": False, "locked": False}} in scenarios
    # Ruled out: a locked administrator account. A1 would apply, but A3 makes it impossible.
    assert {"type": "scenario", "verdict": "rejected", "rules": ["A3", "A1"],
            "when": {"admin": True, "locked": True}} in scenarios


def test_a_rule_restated_without_its_private_symbol_becomes_a_link():
    """A rule restated without its private symbol becomes a link (formalize._links, step 5 of formalize.py).

    D2's outcome `removed` is used by no other rule, so nothing can clash with
    it. Translated again without that symbol, 6 of 8 hand-written "LLM answers"
    say "not retained". That becomes a link (an assumed fact), and with it the
    solver finds the conflict with D4.
    """
    names = symbols("confirmed", "removed", "retained")
    rules = [
        {"id": "D2", "status": "accepted", "antecedent": "confirmed", "consequent": "removed"},
        {"id": "D4", "status": "accepted", "antecedent": "true", "consequent": "retained"},
    ]
    vocab = Vocabulary(names)
    hidden = _symbols_to_hide(vocab, rules)
    # D2 may use its own condition and D4's outcome. D4 may use only D2's outcome.
    assert hidden == {"D2": {"removed"}, "D4": {"confirmed", "retained"}}

    agree = {"reading": "the record is no longer retained", "antecedent": "confirmed",
             "consequent": "(not retained)"}
    cannot = {"reading": "", "antecedent": "confirmed", "consequent": "none"}
    links = _links(vocab, [rules[0]], hidden, [[agree] * 6 + [cannot] * 2], asked=8, facts=[])
    assert links == [{
        "id": "F1",
        "text": "What D2 demands, in the terms of the other requirements: the record is no longer retained",
        "formula": "(=> (and confirmed removed) (not retained))",
        "support": "6/8",
        "restates": "D2",
        "antecedent": "confirmed",
        "consequent": "(not retained)",
    }]
    # Without a majority (4 of 8) there's no link.
    assert _links(vocab, [rules[0]], hidden, [[agree] * 4 + [cannot] * 4], asked=8, facts=[]) == []

    formal = {"symbols": names, "background": links, "rules": rules}
    assert [f for f in analyze(formal) if f["type"] == "conflict"] == [
        {"type": "conflict", "rules": ["D2", "D4"], "facts": ["F1"], "when": {"confirmed": True}},
    ]


def lockers(with_the_full_locker_rule: bool) -> dict:
    """Return a model of parcel lockers: a courier scans a parcel, a recipient enters a pickup code (both events)."""
    rules = [
        {"id": "P1", "antecedent": "(and parcel_scanned compartment_free)", "consequent": "compartment_opened"},
        {"id": "P2", "antecedent": "(and parcel_scanned (not compartment_free))", "consequent": "other_locker_shown"},
        {"id": "P3", "antecedent": "code_entered", "consequent": "compartment_opened"},
    ]
    if not with_the_full_locker_rule:
        del rules[1]
    return {
        "symbols": symbols("parcel_scanned", "compartment_free", "code_entered", "compartment_opened",
                           "other_locker_shown", events=("parcel_scanned", "code_entered")),
        "rules": rules,
    }


def test_a_gap_is_looked_for_once_for_each_event():
    """Without the rule for a full locker, scanning a parcel has an uncovered case, reported for that event.

    Entering a code is always covered. The gap in which no event happens comes
    last, marked as quiet.
    """
    gaps = [f for f in analyze(lockers(with_the_full_locker_rule=False)) if f["type"] == "gap"]
    assert gaps == [
        {"type": "gap", "event": "parcel_scanned",
         "when": {"code_entered": False, "compartment_free": False, "parcel_scanned": True}},
        {"type": "gap", "when": {"code_entered": False, "parcel_scanned": False}, "quiet": True},
    ]

    # With both cases of the scan covered, only the quiet gap is left.
    gaps = [f for f in analyze(lockers(with_the_full_locker_rule=True)) if f["type"] == "gap"]
    assert gaps == [{"type": "gap", "when": {"code_entered": False, "parcel_scanned": False}, "quiet": True}]


def test_a_gap_the_facts_rule_out_is_marked_doubtful():
    """"Free" and "full" are two symbols, so "neither" is a gap, marked doubtful if a fact says one always holds."""
    def formal(rules: list, facts: list) -> dict:
        return {"symbols": symbols("parcel_scanned", "compartment_free", "locker_full", "compartment_opened",
                                   "other_locker_shown", events=("parcel_scanned",)),
                "background": [{"id": f"F{n}", "text": text, "formula": text}
                               for n, text in enumerate(facts, start=1)],
                "rules": rules}

    def scan_gap(formal: dict) -> dict:
        return next(f for f in analyze(formal) if f["type"] == "gap" and f.get("event") == "parcel_scanned")

    both = [{"id": "P1", "antecedent": "(and parcel_scanned compartment_free)", "consequent": "compartment_opened"},
            {"id": "P2", "antecedent": "(and parcel_scanned locker_full)", "consequent": "other_locker_shown"}]
    # "Not both" leaves "neither" possible: the gap stands.
    assert "doubted_by" not in scan_gap(formal(both, ["(not (and compartment_free locker_full))"]))
    # "One of the two always holds": the same gap is still reported, marked doubtful.
    gap = scan_gap(formal(both, ["(or compartment_free locker_full)"]))
    assert gap["doubted_by"] == ["F1"]
    assert gap["when"] == {"parcel_scanned": True, "compartment_free": False, "locker_full": False}
    # Without the rule for a full locker, the fact allows the gap, so it isn't marked.
    gap = scan_gap(formal(both[:1], ["(or compartment_free locker_full)"]))
    assert "doubted_by" not in gap and gap["when"]["compartment_free"] is False


def test_the_gap_search_over_all_situations_is_still_there():
    """by_event=False still looks over all situations, not once for each event: the experiments compare the two."""
    formal = lockers(with_the_full_locker_rule=False)
    vocab = Vocabulary(formal["symbols"])
    gaps = find_gaps(vocab, [vocab.rule(rule) for rule in formal["rules"]], by_event=False)
    assert 1 <= len(gaps) <= 3 and all("event" not in gap and "quiet" not in gap for gap in gaps)


def test_rules_with_nothing_in_common_are_not_tried_together():
    """With two unrelated parts in one document, the conflicts are those of each part."""
    names = symbols("order", "stock", "backorder", "page_printed", "counter_raised")
    rules = [
        {"id": "R2", "antecedent": "(and order (not stock))", "consequent": "backorder"},
        {"id": "R3", "antecedent": "true", "consequent": "(not backorder)"},
        {"id": "P1", "antecedent": "page_printed", "consequent": "counter_raised"},
    ]
    vocab = Vocabulary(names)
    compiled = [vocab.rule(rule) for rule in rules]
    r2, r3, p1 = (_families(vocab, compiled, {})[id(rule)] for rule in compiled)
    assert r2 == r3 != p1
    # A fact that connects the two parts makes them one family.
    linked = _families(vocab, compiled, {"F1": vocab.parse("(=> counter_raised stock)")})
    assert len(set(linked.values())) == 1

    conflicts = [f for f in analyze({"symbols": names, "rules": rules}) if f["type"] == "conflict"]
    assert conflicts == [{"type": "conflict", "rules": ["R2", "R3"], "when": {"order": True, "stock": False}}]


def test_the_quick_test_passes_only_the_groups_that_can_have_a_conflict():
    """_Screen works on a thermostat, with a number, an enum and a fact copied to its own Z3 context."""
    vocab = Vocabulary([
        {"name": "temperature", "sort": "Int", "values": [], "description": "room temperature in C"},
        {"name": "window_open", "sort": "Bool", "values": [], "description": "a window is open"},
        {"name": "mode", "sort": "Enum", "values": ["off", "cooling"], "description": "what the unit does"},
    ])
    hot, window, cold = (vocab.rule(rule) for rule in (
        {"id": "T1", "antecedent": "(> temperature 30)", "consequent": "(= mode cooling)"},
        {"id": "T2", "antecedent": "window_open", "consequent": "(= mode off)"},
        {"id": "T3", "antecedent": "(< temperature 5)", "consequent": "(= mode off)"},
    ))
    screen = _Screen([hot, window, cold], [])
    assert screen.may_clash((hot, window))  # hot, and a window open: cooling and off
    assert not screen.may_clash((hot,)) and not screen.may_clash((window, cold))  # all rules can be obeyed there
    assert not screen.may_clash((hot, cold))  # over 30 and under 5: no such situation
    assert not screen.forbidden((hot, window))  # no rule alone says that it can't be hot with a window open
    # A fact says that no window is open when it's hot, so the situation of T1 and T2 is gone.
    never = vocab.parse("(=> (> temperature 30) (not window_open))")
    assert not _Screen([hot, window, cold], [never]).may_clash((hot, window))
    # A rule that says so, "when it is hot the windows are shut", forbids the situation by itself.
    shut = vocab.rule({"id": "T4", "antecedent": "(> temperature 30)", "consequent": "(not window_open)"})
    with_shut = _Screen([hot, window, cold, shut], [])
    assert with_shut.may_clash((hot, window)) and with_shut.forbidden((hot, window))


def test_a_conflict_between_a_rule_and_a_special_case_of_it_says_so():
    """A conflict between a rule and a special case of it says which rule is the special case.

    R2 applies only where R1 does (its condition entails R1's, not the reverse).
    """
    def conflicts(rules: list[dict]) -> list[dict]:
        formal = {"symbols": symbols("called", "folder_exists", "quiet", "folder_made", "error_thrown",
                                     events=("called",)),
                  "background": [],
                  "rules": [{"status": "accepted", "text": "", "trigger": "called", **rule} for rule in rules]}
        return [f for f in analyze(formal) if f["type"] == "conflict"]

    general = {"id": "R1", "antecedent": "called", "consequent": "folder_made"}
    special = {"id": "R2", "antecedent": "(and called folder_exists)", "consequent": "(not folder_made)"}
    (found,) = conflicts([general, special])
    assert found["rules"] == ["R1", "R2"] and found["special_case"] == {"general": "R1", "special": "R2"}
    assert "doubted_by" not in found and "simultaneous_events" not in found  # it stays a plain conflict
    # The order in the document doesn't matter.
    (found,) = conflicts([{**special, "id": "R1"}, {**general, "id": "R2"}])
    assert found["special_case"] == {"general": "R2", "special": "R1"}
    # A rule that always applies: every rule is a special case of it, so the mark would say nothing.
    (found,) = conflicts([{"id": "R1", "antecedent": "true", "consequent": "(not folder_made)"}, {**general, "id": "R2"}])
    assert "special_case" not in found
    # The same condition, or two conditions of which neither entails the other: no mark.
    (found,) = conflicts([general, {"id": "R2", "antecedent": "called", "consequent": "(not folder_made)"}])
    assert "special_case" not in found
    (found,) = conflicts([{**general, "antecedent": "(and called quiet)"}, special])
    assert "special_case" not in found
