"""Tests for steps 62 to 64 and 67 to 71: one rule of a change against the code of the project (code_check.py).

No LLM, no GPU: the LLM is a stand-in with fixed answers.
"""

from speccheck.code_check import (ALTERS_SYSTEM, CHANGES_SYSTEM, CODE_SYSTEM, GIVES_SYSTEM, LIMITS_SYSTEM, NAMES_SYSTEM,
                                  Known, _verdict, against, altered, capabilities, confirmed, gives, knowledge,
                                  new_names, said)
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
         rests_on: tuple = ("trainee", "prune_hedge"), who: str = "the trainee", by: str = "prune_hedge",
         does: str = "prune the hedge") -> dict:
    return {"who": who, "does": does, "by": by, "symbol": symbol_name, "code": code,
            "rests_on": list(rests_on), "because": "F1: the trainee's definition does not list prune_hedge",
            "formula": formula}


NO = {"needs": [need("no means for it")]}
YES = {"needs": [need("allows it", formula="none", rests_on=())]}


def code_changes(*gets: str, edited: str = "", value: str = "", words: str = "The trainee gets a tool.") -> dict:
    return {"says": "the code changes", "words": words, "edited": edited, "gets": list(gets), "value": value}


HAPPENS = {"says": "what happens", "words": "The trainee keeps the hedges short.", "gets": []}
STAYS = {"says": "stays as it is", "words": "No tool is given to another agent.", "gets": []}


class FakeLLM:
    """Stands in for llm.LLM.

    alters   the answers about what the change alters
    pruning  the answers about what R1 needs; R2 needs nothing that the code makes impossible
    limits   the answers about the limits of a rule
    changes  for a name that was listed as altered, the answers about what the change says of its code;
             of every other listed name all answers are that its code changes, with the words that were
             taken for the change altering it as the part of the code that is edited, and that it gets nothing
    gets     the things of the code that the change is said to give when it is asked about one (GIVES_SYSTEM)
    again    the answers when the limits of a rule are asked about a second time
    """

    def __init__(self, pruning: list[dict], alters: list[dict] = (), limits: list[dict] = (), changes: dict = None,
                 gets: tuple = (), again: list[dict] = ()):
        self.pruning, self.alters, self.limits, self.calls = pruning, list(alters), list(limits), []
        self.changes, self.gets, self.counted, self.again = changes or {}, gets, {}, list(again)

    def ask(self, system, user, schema, samples=1, temperature=0.0, max_tokens=4096):
        if system == ALTERS_SYSTEM:
            self.calls.append("alters")
            return self.alters or [{"alters": []}] * samples
        if system == CHANGES_SYSTEM:
            name = user.split("The name:")[1].split("- ")[1].split(" (")[0]
            self.calls.append(f"changes {name}")
            quote = user.split('altering it:\n"')[1].split('"\n\nWhat the change says')[0]
            return self.changes.get(name, [code_changes(edited=quote)] * samples)
        if system == GIVES_SYSTEM:
            name, thing = (part.split("- ")[1].split(" (")[0] for part in user.split(":\n")[1:3])
            self.calls.append(f"gives {name} {thing}")
            words = user.split("What the change says of itself:\n")[1]
            return [{"gives": "yes", "words": words} if thing in self.gets else {"gives": "no", "words": ""}] * samples
        rule_id = "R1" if PRUNE in user else "R2"
        if system == NAMES_SYSTEM:
            self.calls.append(f"names {rule_id}")
            names = ["trainee", "prune_hedge"] if rule_id == "R1" else ["trainee", "water_bed"]
            return [{"names": names + (["beds.per_day"] if "beds" in user.split("The requirement:")[1] else [])}] * samples
        if system == LIMITS_SYSTEM:
            again = rule_id in self.counted
            self.calls.append(f"limits {rule_id}" + (" again" if again else ""))
            self.counted.setdefault(rule_id, user)
            self.again_user = user if again else getattr(self, "again_user", "")
            assert schema["properties"]["limits"]["items"]["properties"]["limit"]["enum"] == ["beds.per_day"]
            return self.again if again else self.limits
        assert system == CODE_SYSTEM
        self.calls.append(f"code {rule_id}")
        self.user = user if rule_id == "R1" else getattr(self, "user", "")
        return self.pruning if rule_id == "R1" else [{"needs": []}] * samples


def test_a_rule_that_needs_what_the_code_makes_impossible_is_against_the_code():
    formal = model()
    vocab, rule = Vocabulary(formal["symbols"]), formal["rules"][0]
    verdict, facts, end = _verdict(vocab, rule, [NO] * 5 + [YES] * 3, 8)
    assert verdict == "against the code" and end is None
    assert [(fact["formula"], fact["support"], fact["rests_on"]) for fact in facts] == \
        [("(not trainee_prunes)", "5/8", ["trainee", "prune_hedge"])]
    # Half of the answers is not most of them.
    assert _verdict(vocab, rule, [NO] * 4 + [YES] * 4, 8) == ("nothing known", [], None)
    # A thing that the code does not check, or that the change brings, is no fact.
    for code in ("does not check it", "the change brings it", "not said"):
        assert _verdict(vocab, rule, [{"needs": [need(code)]}] * 8, 8) == ("nothing known", [], None)


def test_the_other_verdicts():
    formal = model()
    vocab, rule = Vocabulary(formal["symbols"]), formal["rules"][0]
    never = {"needs": [need("refuses it", symbol_name="hedge_overgrown", formula="(not hedge_overgrown)")]}
    assert _verdict(vocab, rule, [never] * 8, 8)[0] == "never applies"
    beside = {"needs": [need("refuses it", symbol_name="bed_dry", formula="(not bed_dry)")]}
    assert _verdict(vocab, rule, [beside] * 8, 8)[0] == "fine"
    # Of two facts, only the one that the finding needs is kept.
    both = {"needs": NO["needs"] + beside["needs"]}
    verdict, facts, _ = _verdict(vocab, rule, [both] * 8, 8)
    assert verdict == "against the code" and [fact["formula"] for fact in facts] == ["(not trainee_prunes)"]


def test_a_formula_that_cannot_be_read_gives_way_to_the_symbol():
    formal = model()
    vocab, rule = Vocabulary(formal["symbols"]), formal["rules"][0]
    own_names = {"needs": [need("no means for it", formula="(not (has_tool trainee prune_hedge))")]}
    verdict, facts, _ = _verdict(vocab, rule, [own_names] * 8, 8)
    assert verdict == "against the code" and facts[0]["formula"] == "(not trainee_prunes)"
    no_symbol = {"needs": [need("no means for it", symbol_name="none", formula="(not (has_tool trainee prune_hedge))")]}
    assert _verdict(vocab, rule, [no_symbol] * 8, 8) == ("nothing known", [], None)


def test_what_the_change_alters_is_not_held_against_it():
    formal = model()
    vocab, rule = Vocabulary(formal["symbols"]), formal["rules"][0]
    assert _verdict(vocab, rule, [NO] * 8, 8, Known(changes={"trainee"})) == ("nothing known", [], None)
    assert _verdict(vocab, rule, [NO] * 8, 8, Known(changes={"prune_hedge"})) == ("nothing known", [], None)
    assert _verdict(vocab, rule, [NO] * 8, 8, Known(changes={"gardener"}))[0] == "against the code"
    # Also when the answer names it only as the one who acts, and not when it is a part of another name.
    acting = {"needs": [need("no means for it", rests_on=("prune_hedge",), who="the trainee", by="none")]}
    assert _verdict(vocab, rule, [acting] * 8, 8, Known(changes={"trainee"})) == ("nothing known", [], None)
    assert _verdict(vocab, rule, [acting] * 8, 8, Known(changes={"train"}))[0] == "against the code"
    # A tool that refuses stays, whoever meets it: only if the change alters the tool is it left out.
    refused = {"needs": [need("refuses it")]}
    agents = {"trainee", "gardener"}
    assert _verdict(vocab, rule, [refused] * 8, 8, Known(changes={"trainee"}, agents=agents))[0] == "against the code"
    assert _verdict(vocab, rule, [refused] * 8, 8, Known(changes={"prune_hedge"}, agents=agents)) == \
        ("nothing known", [], None)


def test_somebody_who_gets_one_thing_and_lacks_another():
    formal = model()
    vocab, rule = Vocabulary(formal["symbols"]), formal["rules"][0]
    known = {entry["name"] for entry in CATALOG["names"]}

    def verdict(gets: dict, changes=frozenset({"trainee"}), **parts) -> str:
        answer = {"needs": [need("no means for it", **parts)]}
        return _verdict(vocab, rule, [answer] * 8, 8, Known(changes=set(changes), names=known, gets=gets))[0]

    # The change gives the trainee another tool, and the rule needs prune_hedge, which the trainee does not have.
    assert verdict({"trainee": {"water_bed"}}) == "against the code"
    assert verdict({"trainee": {"shape_hedge"}}) == "against the code"
    # It gives the tool that the rule needs, or it alters the trainee in another way: all of that is the change's.
    assert verdict({"trainee": {"prune_hedge"}}) == "nothing known"
    assert verdict({"trainee": {"water_bed", "prune_hedge"}}) == "nothing known"
    assert verdict({"trainee": set()}) == "nothing known" and verdict({}) == "nothing known"
    # The tool that is lacking is altered by the change as well.
    assert verdict({"trainee": {"water_bed"}}, changes={"trainee", "prune_hedge"}) == "nothing known"
    # The answer names no means of the code: it cannot be said what is lacking.
    assert verdict({"trainee": {"water_bed"}}, by="none") == "nothing known"
    assert verdict({"trainee": {"water_bed"}}, by="the trainee's own hands") == "nothing known"


def test_a_listed_name_is_asked_about_again():
    says = "The trainee keeps the hedges short. The gardener gets the tool `shape_hedge`. No setting changes."
    listed = [{"name": "trainee", "quote": "The trainee keeps the hedges short.", "how": "prunes", "support": "6/8"},
              {"name": "gardener", "quote": "The gardener gets the tool `shape_hedge`.", "how": "a tool", "support": "8/8"},
              {"name": "beds.per_day", "quote": "No setting changes.", "how": "raised", "support": "2/8"}]
    llm = FakeLLM([], changes={"trainee": [HAPPENS] * 4 + [code_changes()] * 4,  # half is not most
                               "gardener": [code_changes("`shape_hedge`", "water_bed")] * 3
                               + [code_changes("the tool shape_hedge")] * 3 + [STAYS] * 2,
                               "beds.per_day": [STAYS] * 8})
    kept, others = confirmed(llm, says, CATALOG, listed, {"shape_hedge"})
    assert kept == [{**listed[1], "code": "6/8", "gets": ["shape_hedge", "water_bed"]}]
    assert others == [{**listed[0], "code": "4/8"}, {**listed[2], "code": "0/8"}]
    assert sorted(llm.calls) == ["changes beds.per_day", "changes gardener", "changes trainee"]
    # A thing that fewer than half of them name is not given, and neither is one that is no name of the code or
    # of the change.
    llm = FakeLLM([], changes={"gardener": [code_changes("shape_hedge")] * 5 + [code_changes("water_bed", "a rake")] * 2})
    assert confirmed(llm, says, CATALOG, listed[1:2], {"shape_hedge"})[0][0]["gets"] == ["shape_hedge"]
    assert confirmed(llm, says, CATALOG, []) == ([], [])


def test_a_name_is_altered_only_if_the_change_says_what_it_does_to_the_code():
    says = ("The trainee keeps the hedges short. `water_bed` waits for the frost to pass.\n\n"
            "### New Capabilities\n- `hedges`: short hedges\n\n## Impact\n\n- `agents/trainee.yaml` (the pruning).")
    trainee = {"name": "trainee", "quote": "The trainee keeps the hedges short.", "how": "prunes", "support": "8/8"}

    def kept(*answers: dict, entry: dict = trainee) -> bool:
        llm = FakeLLM([], changes={entry["name"]: list(answers)})
        return bool(confirmed(llm, says, CATALOG, [entry], specs={"hedges"})[0])

    # All answers say that the trainee's code changes. Asked for the part of the code, they name none,
    assert not kept(*[code_changes()] * 8) and not kept(*[code_changes(edited="None")] * 8)
    # or the trainee, or the capability that the change adds, or words that the change does not have.
    assert not kept(*[code_changes(edited="The trainee")] * 4, *[code_changes(edited="`hedges`: short hedges")] * 4)
    assert not kept(*[code_changes(edited="the trainee's definition")] * 8)
    # A file, or words of the change for a part of the code, in at least half of them.
    assert kept(*[code_changes(edited="`agents/trainee.yaml`")] * 4, *[code_changes()] * 4)
    assert kept(*[code_changes(edited="agents/trainee.yaml (the pruning)")] * 8)
    assert not kept(*[code_changes(edited="agents/trainee.yaml")] * 3, *[code_changes()] * 5)
    # The name itself is a part of the code where the change writes it as code.
    tool = {"name": "water_bed", "quote": "`water_bed` waits for the frost to pass.", "how": "waits", "support": "8/8"}
    assert kept(*[code_changes(edited="`water_bed`")] * 8, entry=tool)
    # Words of the change that say who does what are no part of the code: "the trainee keeps", a sentence
    # of the change. Unless the words that the answer quotes write a part as code.
    assert not kept(*[code_changes(edited="The trainee keeps the hedges short")] * 8)
    assert not kept(*[code_changes(edited="the frost")] * 8)
    assert kept(*[code_changes(edited="the frost", words="`water_bed` waits for the frost to pass.")] * 8)


def test_a_limit_with_a_new_number():
    says = "`beds.per_day` is raised from 4 to 8 in `settings.yaml`."
    limit = {"name": "beds.per_day", "quote": says, "how": "raised", "support": "8/8"}
    llm = FakeLLM([], changes={"beds.per_day": [code_changes(value="8")] * 5 + [code_changes(value="`8`")]
                               + [code_changes(value="more"), HAPPENS]})
    assert confirmed(llm, says, CATALOG, [limit])[0] == [{**limit, "code": "7/8", "gets": [], "value": 8}]
    # No number that half of them give: the limit is altered, and it is not known to what.
    llm = FakeLLM([], changes={"beds.per_day": [code_changes(value="8")] * 3 + [code_changes(edited="settings.yaml")] * 5})
    assert confirmed(llm, says, CATALOG, [limit])[0] == [{**limit, "code": "8/8", "gets": []}]
    # A number for a name that is no limit of the catalog is not taken.
    agent = {"name": "trainee", "quote": says, "how": "raised", "support": "8/8"}
    llm = FakeLLM([], changes={"trainee": [code_changes(value="8", edited="settings.yaml")] * 8})
    assert "value" not in confirmed(llm, says, CATALOG, [agent])[0][0]


def test_the_names_that_are_new_with_a_change(tmp_path):
    (tmp_path / "specs" / "hedges").mkdir(parents=True)
    (tmp_path / "proposal.md").write_text(
        "## What Changes\n\n- A new tool, `shape_hedge`, cuts a hedge to a form. It needs `prune_hedge` first.\n\n"
        "## Impact\n\n- `garden/tools.py`: the tool; `beds.per_week` in `settings.yaml`.\n", encoding="utf-8")
    (tmp_path / "specs" / "hedges" / "spec.md").write_text(
        "## ADDED Requirements\n\n### Requirement: Forms\n\nThe `apprentice` SHALL call rake_leaves after it, "
        "for up to `n` hedges.\n", encoding="utf-8")
    # Written as code and not in the catalog; no file, no single letter, no name that the code has.
    assert new_names(tmp_path, CATALOG) == {"shape_hedge", "beds.per_week", "apprentice", "rake_leaves"}
    # The name of a capability of the change is no name of the code.
    (tmp_path / "specs" / "hedge-forms").mkdir()
    (tmp_path / "proposal.md").write_text("### New Capabilities\n- `hedge-forms`: forms; `shape_hedge`\n", encoding="utf-8")
    assert capabilities(tmp_path) == {"hedges", "hedge-forms"}
    assert new_names(tmp_path, CATALOG) == {"shape_hedge", "apprentice", "rake_leaves"}


def test_what_is_new_with_the_change_is_not_held_against_it():
    formal = model()
    vocab, rule = Vocabulary(formal["symbols"]), formal["rules"][0]
    known, new = {entry["name"] for entry in CATALOG["names"]}, {"shape_hedge", "apprentice"}

    def verdict(**parts) -> str:
        answer = {"needs": [need("no means for it", rests_on=("trainee",), **parts)]}
        return _verdict(vocab, rule, [answer] * 8, 8, Known(new=new, names=known))[0]

    # The trainee lacks a tool that the code does not have at all: the change brings it.
    assert verdict(by="shape_hedge", does="cut the hedge to a form") == "nothing known"
    assert verdict(by="the tool shape_hedge of the trainee", does="cut the hedge to a form") == "nothing known"
    assert verdict(by="none", does="make a successful call of shape_hedge") == "nothing known"
    # The one who acts is new: what they have is the change's to say.
    assert verdict(who="the apprentice", by="prune_hedge") == "nothing known"
    # A tool that the code has, and that the trainee does not have, is still a demand against the code,
    assert verdict(by="prune_hedge") == "against the code"
    # also when the answer names a new tool next to it,
    assert verdict(by="shape_hedge and prune_hedge") == "against the code"
    assert verdict(by="none", does="call shape_hedge and then prune_hedge") == "against the code"
    # and a new name that is a plain word does not excuse what has to be done.
    assert verdict(by="none", does="let the apprentice watch") == "against the code"
    # A tool that refuses is not opened by a new name.
    refused = {"needs": [need("refuses it", by="shape_hedge")]}
    assert _verdict(vocab, rule, [refused] * 8, 8, Known(new=new, names=known))[0] == "against the code"


def counting(most: int) -> tuple[Vocabulary, dict]:
    """ "WHEN n beds are dry, for any n from 1 to `most` THEN the trainee waters each of them" """
    symbols = [{"name": "dry_beds", "sort": "Int", "values": [], "description": "the beds that are dry", "event": False},
               {"name": "watered", "sort": "Int", "values": [], "description": "the beds watered", "event": False}]
    rule = {"id": "R3", "text": f"WHEN n beds are dry, for any n from 1 to {most} THEN the trainee waters each of them",
            "status": "accepted", "antecedent": f"(and (>= dry_beds 1) (<= dry_beds {most}))",
            "consequent": "(= watered dry_beds)"}
    return Vocabulary(symbols), rule


def count(number: str, given_work: str = "once", holds_for: str = "not said") -> dict:
    return {"limits": [{"limit": "beds.per_day", "of": "the trainee", "given_work": given_work, "holds_for": holds_for,
                        "counted": "one watering for each dry bed", "number": number}]}


def test_our_code_compares_a_count_with_the_limit():
    limit = Known(values={"beds.per_day": 4})
    # Up to 6 beds, and 4 can be watered in a day: with 3 beds the rule can be obeyed, with 6 it cannot.
    vocab, rule = counting(6)
    verdict, facts, end = _verdict(vocab, rule, [{"needs": []}] * 8, 8, counts=[count("dry_beds")] * 8, known=limit)
    assert verdict == "against the code" and end == {"symbol": "dry_beds", "value": 6, "end": "largest"}
    assert facts[0]["rests_on"] == ["beds.per_day"] and facts[0]["support"] == "8/8"
    assert facts[0]["text"].startswith("beds.per_day is 4, and the requirement takes dry_beds of it")
    # Up to 4 beds: as many as the limit allows. The fact then says nothing that the rule does not say.
    vocab, rule = counting(4)
    assert _verdict(vocab, rule, [{"needs": []}] * 8, 8, counts=[count("dry_beds")] * 8, known=limit) == \
        ("nothing known", [], None)
    # One more for each bed than there is: over the limit at 4 beds. A lower count that most answers give wins.
    assert _verdict(vocab, rule, [{"needs": []}] * 8, 8, counts=[count("(+ 1 dry_beds)")] * 8, known=limit)[0] == \
        "against the code"
    mixed = [count("(+ 1 dry_beds)")] * 3 + [count("dry_beds")] * 5
    assert _verdict(vocab, rule, [{"needs": []}] * 8, 8, counts=mixed, known=limit) == ("nothing known", [], None)
    # A number that cannot be read, or that too few answers give, is no fact.
    assert _verdict(vocab, rule, [{"needs": []}] * 8, 8, counts=[count("dry_beds + 1")] * 8, known=limit) == \
        ("nothing known", [], None)
    vocab, rule = counting(6)
    assert _verdict(vocab, rule, [{"needs": []}] * 8, 8, counts=[count("dry_beds")] * 4 + [{"limits": []}] * 4,
                    known=limit) == ("nothing known", [], None)
    # The trainee is sent out once for each dry bed. All the times together are held against the limit only
    # where the code says that the limit is for all of them together.
    for holds_for, expected in (("all together", "against the code"), ("each time", "nothing known"),
                                ("not said", "nothing known")):
        several = [count("dry_beds", "several times", holds_for)] * 8
        assert _verdict(vocab, rule, [{"needs": []}] * 8, 8, counts=several, known=limit)[0] == expected
    # A count that is a plain number: the rule cannot be obeyed at all.
    assert _verdict(vocab, rule, [{"needs": []}] * 8, 8, counts=[count("5")] * 8, known=limit)[::2] == \
        ("against the code", None)


def test_what_the_model_itself_calls_over_a_counted_limit_is_left_out():
    vocab, rule = counting(4)
    own = {"needs": [need("limit too low", symbol_name="watered", formula="(<= watered 2)",
                          rests_on=("trainee", "beds.per_day"))]}
    assert _verdict(vocab, rule, [own] * 8, 8, Known(values={}))[0] == "against the code"  # the limit has no number
    assert _verdict(vocab, rule, [own] * 8, 8, Known(values={"beds.per_day": 4})) == ("nothing known", [], None)
    # The same formula for a tool that refuses stays.
    refuses = {"needs": [{**own["needs"][0], "code": "refuses it"}]}
    assert _verdict(vocab, rule, [refuses] * 8, 8, Known(values={"beds.per_day": 4}))[0] == "against the code"


def test_a_rule_with_its_own_fact_is_tried_at_the_ends_of_its_range():
    # The model's own fact "not 5 or more beds and all watered" lets the rule pass with 3 beds; with 6 it does not.
    vocab, rule = counting(6)
    own = {"needs": [need("refuses it", symbol_name="watered", rests_on=("water_bed",),
                          formula="(not (and (>= dry_beds 5) (= watered dry_beds)))")]}
    verdict, _, end = _verdict(vocab, rule, [own] * 8, 8)
    assert verdict == "against the code" and end == {"symbol": "dry_beds", "value": 6, "end": "largest"}


def test_a_limit_that_too_few_answers_count_is_asked_about_again():
    formal = model()
    formal["symbols"] += [{"name": name, "sort": "Int", "values": [], "description": name, "event": False}
                          for name in ("dry_beds", "watered")]
    formal["rules"].append(counting(6)[1])
    # 3 of the 8 answers count the waterings of up to 6 beds against the 4 of a day: too few to keep, and with
    # their count the rule cannot be obeyed with 6 beds. Asked again, with that limit named, 5 of 8 count them.
    few = [count("dry_beds")] * 3 + [{"limits": []}] * 5
    llm = FakeLLM([YES] * 8, limits=few, again=[count("dry_beds")] * 5 + [{"limits": []}] * 3)
    findings = against(llm, [formal], [{"R1", "R3"}], CATALOG)
    assert sorted(call for call in llm.calls if call.startswith("limits")) == ["limits R1", "limits R2", "limits R2 again"]
    assert [f["rules"] for f in findings] == [["R3"]] and findings[0]["code_facts"][0]["support"] == "5/8"
    assert formal["code_rules"][1]["asked_again"] == ["beds.per_day"] and "asked_again" not in formal["code_rules"][0]
    assert "Above all: does the requirement make anything happen that beds.per_day counts?" in llm.again_user
    assert "- beds.per_day (setting), value 4: beds watered in a day" in llm.again_user
    # Asked again, too few count it once more: nothing is found.
    llm = FakeLLM([YES] * 8, limits=few, again=[count("dry_beds")] * 4 + [{"limits": []}] * 4)
    assert against(llm, [formal], [{"R1", "R3"}], CATALOG) == []
    # A count with which the rule can be obeyed is not asked about again, however few give it.
    llm = FakeLLM([YES] * 8, limits=[count("1")] * 3 + [{"limits": []}] * 5, again=[count("dry_beds")] * 8)
    assert against(llm, [formal], [{"R1", "R3"}], CATALOG) == [] and "limits R2 again" not in llm.calls


def test_against_counts_the_calls_of_every_rule_against_every_limit():
    formal = model()
    formal["symbols"] += [{"name": name, "sort": "Int", "values": [], "description": name, "event": False}
                          for name in ("dry_beds", "watered")]
    formal["rules"].append(counting(6)[1])
    llm = FakeLLM([YES] * 8, limits=[count("dry_beds")] * 8)
    findings = against(llm, [formal], [{"R1", "R3"}], CATALOG)
    # R1, about pruning, does not name the limit of beds, and its calls are counted against it all the same:
    # every limit is shown with its number.
    assert [call for call in llm.calls if call.startswith("limits")] == ["limits R1", "limits R2"]
    assert "- beds.per_day (setting), value 4: beds watered in a day" in llm.counted["R1"]
    assert [(f["rules"], f["at_end"]) for f in findings] == [(["R3"], {"symbol": "dry_beds", "value": 6, "end": "largest"})]
    assert formal["code_rules"][1]["at_end"]["value"] == 6 and "at_end" not in formal["code_rules"][0]
    sheet = evidence(findings[0], formal)
    assert "The requirement leaves dry_beds open. This is with the largest value that its condition allows, 6" in sheet
    # The names that are new with the change go to the verdict.
    lacks = {"needs": [need("no means for it", rests_on=("trainee",), by="shape_hedge")]}
    assert against(FakeLLM([lacks] * 8), [model()], [{"R1"}], CATALOG, new={"shape_hedge"}) == []
    assert len(against(FakeLLM([lacks] * 8), [model()], [{"R1"}], CATALOG)) == 1
    # A limit that the change raises is counted against its new number: 6 beds fit 8, and do not fit 5.
    raised = {"alters": [{"name": "beds.per_day", "quote": "`beds.per_day` is raised to 8.", "how": "raised to 8"}]}
    eight, five = ({"beds.per_day": [code_changes(value=number)] * 8} for number in ("8", "5"))
    llm = FakeLLM([YES] * 8, [raised] * 8, limits=[count("dry_beds")] * 8, changes=eight)
    assert against(llm, [formal], [{"R1", "R3"}], CATALOG, "`beds.per_day` is raised to 8.") == []
    assert formal["code_alters"][0]["value"] == 8 and "- beds.per_day: value 8" in llm.user
    llm = FakeLLM([YES] * 8, [raised] * 8, limits=[count("dry_beds")] * 8, changes=five)
    findings = against(llm, [formal], [{"R1", "R3"}], CATALOG, "`beds.per_day` is raised to 8.")
    assert findings[0]["code_facts"][0]["text"].startswith("beds.per_day is 5 with the change, and the requirement takes")
    # A limit that the change alters without a number that can be read is not counted against: the catalog
    # has its old number.
    llm = FakeLLM([YES] * 8, [raised] * 8, limits=[count("dry_beds")] * 8)
    assert against(llm, [formal], [{"R1", "R3"}], CATALOG, "`beds.per_day` is raised to 8.") == []
    assert not [call for call in llm.calls if call.startswith("limits")]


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
    llm = FakeLLM([NO] * 8, [gets] * 8, gets=("prune_hedge",))
    formal = model()
    assert against(llm, [formal], [{"R1"}], CATALOG, "The trainee gets the tool `prune_hedge`.") == []
    assert formal["code_rules"][0]["verdict"] == "nothing known"
    assert formal["code_alters"][0]["name"] == "trainee" and "- trainee: gets it" in llm.user
    assert formal["code_alters"][0]["code"] == "8/8" and formal["code_not_altered"] == []
    # The change says what the trainee does, and not that its code changes: the rule is held against the code.
    llm = FakeLLM([NO] * 8, [gets] * 8, changes={"trainee": [HAPPENS] * 6 + [code_changes()] * 2})
    formal = model()
    assert len(against(llm, [formal], [{"R1"}], CATALOG, "The trainee gets the tool `prune_hedge`.")) == 1
    assert formal["code_alters"] == [] and formal["code_not_altered"][0]["code"] == "2/8"
    assert "- nothing of the names below" in llm.user
    # The change gives the trainee another tool than the one that the rule needs: the model is shown which.
    llm = FakeLLM([NO] * 8, [gets] * 8, changes={"trainee": [code_changes("water_bed")] * 8})
    assert len(against(llm, [model()], [{"R1"}], CATALOG, "The trainee gets the tool `prune_hedge`.")) == 1
    assert "- trainee: gets water_bed" in llm.user


def test_a_name_that_is_altered_and_gets_nothing_by_name():
    says = ("The trainee prunes the hedges from now on.\n\n## Impact\n\n- `agents/trainee.yaml` (the pruning); "
            "`prune_hedge` is listed there.")
    listed = {"alters": [{"name": "trainee", "quote": "`agents/trainee.yaml` (the pruning)", "how": "its file"}]}
    # The trainee has no means for prune_hedge, and the answers about the trainee name nothing that it gets:
    # the model is asked about that tool. The change gives it,
    llm = FakeLLM([NO] * 8, [listed] * 8, gets=("prune_hedge",))
    formal = model()
    assert against(llm, [formal], [{"R1"}], CATALOG, says) == []
    assert formal["code_gives"] == [{"name": "trainee", "thing": "prune_hedge", "yes": "8/8"}]
    assert llm.calls.count("gives trainee prune_hedge") == 1
    # or it does not: the file of the trainee is edited for another thing.
    llm = FakeLLM([NO] * 8, [listed] * 8)
    formal = model()
    assert len(against(llm, [formal], [{"R1"}], CATALOG, says)) == 1
    assert formal["code_gives"] == [{"name": "trainee", "thing": "prune_hedge", "yes": "0/8"}]
    # An answer counts as yes only with words of the change, and only if they name the tool: "(the pruning)"
    # next to the file of the trainee does not give the trainee `prune_hedge`.
    class Says(FakeLLM):
        def __init__(self, words: str):
            super().__init__([])
            self.words = words

        def ask(self, system, user, schema, samples=1, temperature=0.0, max_tokens=4096):
            return [{"gives": "yes", "words": self.words}] * samples

    for words, yes in (("The trainee gets `prune_hedge`.", 0), ("`agents/trainee.yaml` (the pruning)", 0),
                       ("`prune_hedge` is listed there.", 8)):
        assert gives(Says(words), says, CATALOG, [("trainee", "prune_hedge")]) == {"trainee": {"prune_hedge": f"{yes}/8"}}
    # A name that gets things by name is not asked about, and neither is one that the rule does not have do the thing.
    llm = FakeLLM([NO] * 8, [listed] * 8, changes={"trainee": [code_changes("water_bed")] * 8})
    assert len(against(llm, [model()], [{"R1"}], CATALOG, says)) == 1 and not [c for c in llm.calls if c.startswith("gives")]
    other = {"needs": [need("no means for it", who="the gardener", rests_on=("gardener", "trainee"))]}
    llm = FakeLLM([other] * 8, [listed] * 8)
    assert against(llm, [model()], [{"R1"}], CATALOG, says) == [] and not [c for c in llm.calls if c.startswith("gives")]
    # Nor is the model asked about somebody who has things themselves: handing work to the gardener takes no tool.
    hand = {"needs": [need("no means for it", by="the gardener", rests_on=("trainee", "gardener"))]}
    llm = FakeLLM([hand] * 8, [listed] * 8)
    assert against(llm, [model()], [{"R1"}], CATALOG, says) == [] and not [c for c in llm.calls if c.startswith("gives")]


def test_a_rule_that_does_not_say_who_does_a_thing():
    formal = model()
    vocab = Vocabulary(formal["symbols"])
    holders = {"water_bed": {"trainee", "gardener"}, "prune_hedge": {"gardener"}}
    lacks = {"needs": [need("no means for it")]}

    def verdict(text: str, answer: dict = lacks, has: dict = holders) -> str:
        return _verdict(vocab, {**formal["rules"][0], "text": text}, [answer] * 8, 8, Known(holders=has))[0]

    # "The trainee cannot prune", of a rule that says that the hedge is pruned: the gardener can.
    assert verdict("WHEN a hedge is overgrown THEN it is pruned") == "nothing known"
    assert verdict("WHEN a hedge is overgrown THEN the Trainee prunes it") == "against the code"
    # Named in the condition only, as the one who is asked: the rule does not say that the trainee prunes.
    assert verdict("WHEN the trainee is asked to tidy the garden THEN the hedge is pruned") == "nothing known"
    assert verdict("WHEN the trainee is asked to tidy the garden THEN the trainee prunes the hedge") == "against the code"
    assert verdict("The trainee prunes the hedge when it is overgrown") == "against the code"  # no THEN: read whole
    # The answer names nobody of the code as the one who lacks the tool.
    nobody = {"needs": [need("no means for it", who="the garden", rests_on=("prune_hedge",))]}
    assert verdict("WHEN a hedge is overgrown THEN it is pruned", nobody) == "nothing known"
    # Nobody else has the means, or the answer names none: the finding stays.
    assert verdict("WHEN a hedge is overgrown THEN it is pruned", has={"prune_hedge": {"trainee"}}) == "against the code"
    no_means = {"needs": [need("no means for it", by="none", rests_on=("trainee",))]}
    assert verdict("WHEN a hedge is overgrown THEN it is pruned", no_means) == "against the code"
    # A tool that refuses is held against the rule whoever calls it.
    refused = {"needs": [need("refuses it")]}
    assert verdict("WHEN a hedge is overgrown THEN it is pruned", refused) == "against the code"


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
    raised = knowledge(CATALOG, {"beds.per_day"}, {"beds.per_day": 8})
    assert "- beds.per_day (setting), value 8 with the change (4 before it): beds watered in a day" in raised
    assert "- gardener has tool: water_bed, prune_hedge (these and no others)" in text
    assert "Facts" not in text


def test_one_who_passes_no_work_on_is_shown_so():
    # Work passes between agents: the gardener passes it to the trainee. That the trainee passes it to nobody
    # is said, not only that "passes work to trainee: only gardener".
    catalog = {**CATALOG, "connections": CATALOG["connections"] + [
        {"from": "gardener", "link": "passes work to", "to": "trainee", "source": "agents/gardener.yaml"}]}
    text = knowledge(catalog, {"trainee", "gardener"})
    assert "- trainee passes work to: none" in text and "- gardener passes work to: trainee (these and no others)" in text
    assert "passes work to: none" not in knowledge(catalog, {"water_bed", "gardener"})
    # An agent has tools, and a tool has none: "has tool" is no link between two of one kind.
    assert "has tool: none" not in text and "has tool: none" not in knowledge(CATALOG, {"trainee", "gardener"})


def test_a_finding_against_the_code_in_the_report():
    formal = model()
    findings = against(FakeLLM([NO] * 8), [formal], [{"R1"}], CATALOG)
    sheet = evidence(findings[0], formal)
    assert sheet.startswith("Requirement R1 demands what the code of the project, as it is, does not allow")
    assert "the trainee cannot prune the hedge (no means for it)" in sheet and "[trainee, prune_hedge]" in sheet
    report = render(findings, [formal], "hedges")
    assert "1 demand(s) against the code" in report and "## 1. Against the code" in report
    assert "*Proven, if the catalog of the code is right:*" in report
