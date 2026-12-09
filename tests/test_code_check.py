"""Tests for step 62: one rule of a change against the code of the project (code_check.py).

No LLM, no GPU: the LLM is a stand-in with fixed answers.
"""

from speccheck.code_check import (ALTERS_SYSTEM, CODE_SYSTEM, NAMES_SYSTEM, _verdict, against, altered, knowledge,
                                  said)
from speccheck.explain import evidence, render
from speccheck.logic import Vocabulary

PRUNE = "WHEN a hedge is overgrown THEN the trainee prunes it"
WATER = "WHEN a bed is dry THEN the trainee waters it"
CATALOG = {
    "names": [{"name": "trainee", "kind": "agent", "says": "helps in the garden"},
              {"name": "gardener", "kind": "agent", "says": "keeps the garden"},
              {"name": "prune_hedge", "kind": "tool", "is": "write", "says": "cuts a hedge back"},
              {"name": "water_bed", "kind": "tool", "is": "write", "says": "waters a bed"},
              {"name": "beds.per_day", "kind": "setting", "value": 4, "says": "beds watered in a day"}],
    "connections": [{"from": "trainee", "link": "has tool", "to": "water_bed", "source": "agents/trainee.yaml"},
                    {"from": "gardener", "link": "has tool", "to": "water_bed", "source": "agents/gardener.yaml"},
                    {"from": "gardener", "link": "has tool", "to": "prune_hedge", "source": "agents/gardener.yaml"}],
    "facts": [{"id": "F1", "text": "Only an agent whose definition lists a tool may call it.", "about": ["prune_hedge"],
               "from": "comment", "quote": "only an agent whose definition lists a tool may call it",
               "source": "garden/run.py:12", "status": "proposed"},
              {"id": "F2", "text": "A day ends at dusk.", "about": [], "from": "comment", "quote": "a day ends at dusk",
               "source": "garden/run.py:30", "status": "proposed"}],
}


def symbol(name: str) -> dict:
    return {"name": name, "sort": "Bool", "values": [], "description": f"about {name}", "event": False}


def model() -> dict:
    return {"symbols": [symbol("hedge_overgrown"), symbol("trainee_prunes"), symbol("bed_dry"), symbol("trainee_waters")],
            "rules": [{"id": "R1", "text": PRUNE, "status": "accepted",
                       "antecedent": "hedge_overgrown", "consequent": "trainee_prunes"},
                      {"id": "R2", "text": WATER, "status": "accepted",
                       "antecedent": "bed_dry", "consequent": "trainee_waters"}]}


def need(code: str, symbol_name: str = "trainee_prunes", formula: str = "(not trainee_prunes)",
         rests_on: tuple = ("trainee", "prune_hedge"), who: str = "the trainee", by: str = "prune_hedge") -> dict:
    return {"who": who, "does": "prune the hedge", "by": by, "symbol": symbol_name, "code": code,
            "rests_on": list(rests_on), "because": "F1: the trainee's definition does not list prune_hedge",
            "formula": formula}


NO = {"needs": [need("no means for it")]}
YES = {"needs": [need("allows it", formula="none", rests_on=())]}


class FakeLLM:
    """Stands in for llm.LLM.

    alters   the answers about what the change alters
    pruning  the answers about what R1 needs; R2 needs nothing that the code makes impossible
    """

    def __init__(self, pruning: list[dict], alters: list[dict] = ()):
        self.pruning, self.alters, self.calls = pruning, list(alters), []

    def ask(self, system, user, schema, samples=1, temperature=0.0, max_tokens=4096):
        if system == ALTERS_SYSTEM:
            self.calls.append("alters")
            return self.alters or [{"alters": []}] * samples
        rule_id = "R1" if PRUNE in user else "R2"
        if system == NAMES_SYSTEM:
            self.calls.append(f"names {rule_id}")
            names = ["trainee", "prune_hedge"] if rule_id == "R1" else ["trainee", "water_bed"]
            return [{"names": names}] * samples
        assert system == CODE_SYSTEM
        self.calls.append(f"code {rule_id}")
        self.user = user if rule_id == "R1" else getattr(self, "user", "")
        return self.pruning if rule_id == "R1" else [{"needs": []}] * samples


def test_a_rule_that_needs_what_the_code_makes_impossible_is_against_the_code():
    formal = model()
    vocab, rule = Vocabulary(formal["symbols"]), formal["rules"][0]
    verdict, facts = _verdict(vocab, rule, [NO] * 5 + [YES] * 3, 8)
    assert verdict == "against the code"
    assert [(fact["formula"], fact["support"], fact["rests_on"]) for fact in facts] == \
        [("(not trainee_prunes)", "5/8", ["trainee", "prune_hedge"])]
    # Half of the answers is not most of them.
    assert _verdict(vocab, rule, [NO] * 4 + [YES] * 4, 8) == ("nothing known", [])
    # A thing that the code does not check, or that the change brings, is no fact.
    for code in ("does not check it", "the change brings it", "not said"):
        assert _verdict(vocab, rule, [{"needs": [need(code)]}] * 8, 8) == ("nothing known", [])


def test_the_other_verdicts():
    formal = model()
    vocab, rule = Vocabulary(formal["symbols"]), formal["rules"][0]
    never = {"needs": [need("refuses it", symbol_name="hedge_overgrown", formula="(not hedge_overgrown)")]}
    assert _verdict(vocab, rule, [never] * 8, 8)[0] == "never applies"
    beside = {"needs": [need("refuses it", symbol_name="bed_dry", formula="(not bed_dry)")]}
    assert _verdict(vocab, rule, [beside] * 8, 8)[0] == "fine"
    # Of two facts, only the one that the finding needs is kept.
    both = {"needs": NO["needs"] + beside["needs"]}
    verdict, facts = _verdict(vocab, rule, [both] * 8, 8)
    assert verdict == "against the code" and [fact["formula"] for fact in facts] == ["(not trainee_prunes)"]


def test_a_formula_that_cannot_be_read_gives_way_to_the_symbol():
    formal = model()
    vocab, rule = Vocabulary(formal["symbols"]), formal["rules"][0]
    own_names = {"needs": [need("no means for it", formula="(not (has_tool trainee prune_hedge))")]}
    verdict, facts = _verdict(vocab, rule, [own_names] * 8, 8)
    assert verdict == "against the code" and facts[0]["formula"] == "(not trainee_prunes)"
    no_symbol = {"needs": [need("no means for it", symbol_name="none", formula="(not (has_tool trainee prune_hedge))")]}
    assert _verdict(vocab, rule, [no_symbol] * 8, 8) == ("nothing known", [])


def test_what_the_change_alters_is_not_held_against_it():
    formal = model()
    vocab, rule = Vocabulary(formal["symbols"]), formal["rules"][0]
    assert _verdict(vocab, rule, [NO] * 8, 8, {"trainee"}) == ("nothing known", [])
    assert _verdict(vocab, rule, [NO] * 8, 8, {"prune_hedge"}) == ("nothing known", [])
    assert _verdict(vocab, rule, [NO] * 8, 8, {"gardener"})[0] == "against the code"
    # Also when the answer names it only as the one who acts, and not when it is a part of another name.
    acting = {"needs": [need("no means for it", rests_on=("prune_hedge",), who="the trainee", by="none")]}
    assert _verdict(vocab, rule, [acting] * 8, 8, {"trainee"}) == ("nothing known", [])
    assert _verdict(vocab, rule, [acting] * 8, 8, {"train"})[0] == "against the code"
    # A tool that refuses stays, whoever meets it: only if the change alters the tool is it left out.
    refused = {"needs": [need("refuses it")]}
    agents = {"trainee", "gardener"}
    assert _verdict(vocab, rule, [refused] * 8, 8, {"trainee"}, agents)[0] == "against the code"
    assert _verdict(vocab, rule, [refused] * 8, 8, {"prune_hedge"}, agents) == ("nothing known", [])


def test_a_name_is_altered_only_with_words_of_the_change():
    says = "## What Changes\n\n- The trainee gets the tool `prune_hedge`.\n- No setting changes."
    right = {"name": "trainee", "quote": "The trainee gets the tool `prune_hedge`.", "how": "gets prune_hedge"}
    invented = {"name": "gardener", "quote": "The gardener loses the tool.", "how": "loses a tool"}
    llm = FakeLLM([], [{"alters": [right, invented]}] * 2 + [{"alters": [invented]}] * 6)
    assert altered(llm, says, CATALOG) == [{**right, "support": "2/8"}]
    assert altered(FakeLLM([], [{"alters": [right]}] + [{"alters": []}] * 7), says, CATALOG) == []  # one answer of 8
    assert altered(llm, "", CATALOG) == []


def test_against_asks_about_the_rules_of_the_change_and_reports_each_once():
    llm = FakeLLM([NO] * 8)
    first, second = model(), model()
    findings = against(llm, [first, second], [{"R1"}, {"R1"}], CATALOG, "The trainee keeps the hedges short.")
    assert llm.calls.count("alters") == 1 and "names R2" not in llm.calls and llm.calls.count("code R1") == 2
    assert [(f["type"], f["rules"], f["parts"], f["model"], f["names"]) for f in findings] == \
        [("code", ["R1"], "2/2", 0, ["trainee", "prune_hedge"])]
    assert first["code_rules"] == [{"rule": "R1", "names": ["trainee", "prune_hedge"], "verdict": "against the code",
                                    "facts": findings[0]["code_facts"]}]
    assert first["code_alters"] == []
    # The model is shown the complete lists of the names, and the facts about them only.
    assert "- trainee has tool: water_bed (these and no others)" in llm.user
    assert "- has tool prune_hedge: only gardener" in llm.user
    assert "F1 (garden/run.py:12)" in llm.user and "F2" not in llm.user
    # One document: no count of parts.
    assert "parts" not in against(FakeLLM([NO] * 8), [model()], [{"R1", "R2"}], CATALOG)[0]


def test_against_leaves_out_what_the_change_alters():
    gets = {"alters": [{"name": "trainee", "quote": "The trainee gets the tool `prune_hedge`.", "how": "gets it"}]}
    llm = FakeLLM([NO] * 8, [gets] * 8)
    formal = model()
    assert against(llm, [formal], [{"R1"}], CATALOG, "The trainee gets the tool `prune_hedge`.") == []
    assert formal["code_rules"][0]["verdict"] == "nothing known"
    assert formal["code_alters"][0]["name"] == "trainee" and "- trainee: gets it" in llm.user


def test_what_a_change_says_of_itself(tmp_path):
    (tmp_path / "specs" / "hedges").mkdir(parents=True)
    (tmp_path / "proposal.md").write_text("## What Changes\n\n- No tool is added.\n", encoding="utf-8")
    (tmp_path / "specs" / "hedges" / "spec.md").write_text(
        "# Hedges\n\n## Purpose\n\nHedges stay short.\n\n## ADDED Requirements\n\n### Requirement: Pruning\n",
        encoding="utf-8")
    text = said(tmp_path)
    assert "No tool is added." in text and "Hedges stay short." in text and "Pruning" not in text


def test_the_names_of_one_kind_are_shown_with_their_values():
    text = knowledge(CATALOG, {"beds.per_day", "gardener"})
    assert "- beds.per_day (setting), value 4: beds watered in a day" in text
    assert "- gardener has tool: water_bed, prune_hedge (these and no others)" in text
    assert "Facts" not in text


def test_a_finding_against_the_code_in_the_report():
    formal = model()
    findings = against(FakeLLM([NO] * 8), [formal], [{"R1"}], CATALOG)
    sheet = evidence(findings[0], formal)
    assert sheet.startswith("Requirement R1 demands what the code of the project, as it is, does not allow")
    assert "the trainee cannot prune the hedge (no means for it)" in sheet and "[trainee, prune_hedge]" in sheet
    report = render(findings, [formal], "hedges")
    assert "1 demand(s) against the code" in report and "## 1. Against the code" in report
    assert "*Proven, if the catalog of the code is right:*" in report
