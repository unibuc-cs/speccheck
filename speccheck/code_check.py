"""code_check.py: one rule of a change against the code of the project. LLM, then Z3.

A change can demand something that no spec forbids and that the code, as it
is, does not allow: "the seo agent publishes the page itself", where the
definition of that agent does not list the tool that publishes, and the
change says that no definition changes. The catalog of the project
(catalog.py) says what the code allows. This check holds each rule of the
change against it:

1. The model reads what the change says of itself, and lists the names of
   the catalog that the change says it alters: an agent that gets a tool, a
   skill whose procedure changes. It copies the words that say so (8
   answers; a name that a quarter of them give, with words that are in the
   change, is taken). What the change alters is not held against it.
2. For each rule the model names the entries of the catalog that the rule
   is about (8 answers; a name that a quarter of them give is taken).
3. The model is given those names, their connections and the facts about
   them. It says what has to happen for the rule to be obeyed, thing by
   thing, and of each what the code says of it. For a thing that the code
   makes impossible it gives the names of the code that do so and the
   symbol of the rule that says the thing happens, and that gives a
   formula: the symbol is never true. A thing that rests on a name of step
   1 is left out (8 answers; a formula that most of them agree on is kept,
   as for the assumed facts).
4. The solver asks: is there a situation that the code allows in which the
   rule applies? Can the rule be obeyed in one? If it applies and cannot be
   obeyed, that is a finding: the rule demands what the code does not allow.

The formulas of the code are used for this question only. They are not
added to the assumed facts: there one rule that cannot be obeyed would read
as "the spec forbids this situation" and hide other findings (T78).
"""

import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import z3

from .catalog import plain
from .formalize import _agreed_facts, _fact_formula, _symbol_list
from .llm import LLM
from .logic import Vocabulary

# A name is taken when at least this share of the answers gives it. Low: a
# name of a rule that is missed cannot be made up for later, and a name
# that the change alters and that is missed gives a false finding.
NAMES_SHARE = 0.25
# How much of the change's own text the model is shown.
SAYS_LIMIT = 8000  # characters
# What the code can say of a thing that a rule needs. Only the first three
# make it impossible. The others are there so that the model has a place for
# what is no finding: asked only "is it allowed?", it also said "no" where
# the code does not check something, and where the change itself brings it.
IMPOSSIBLE = ["no means for it", "refuses it", "limit too low"]
OTHER = ["allows it", "does not check it", "the change brings it", "not said"]

ALTERS_SYSTEM = """\
You are given what a change to a software system says of itself, and the \
names that the code of the system declares.

A change alters some parts of the code and leaves the others as they are. \
List the names that the change says it alters, with:
- name: the name, exactly as the list has it.
- quote: the words of the change that say so, copied exactly.
- how: in a few words, what changes about it.

The change alters a name if it says, in its own words, that
- an agent gets a tool, a skill or a right that it did not have, or loses \
one, or its definition is edited: the agent;
- the procedure or the text of a skill changes: the skill;
- a tool behaves in a new way, or the code behind it is edited: the tool;
- a setting gets another value: the setting.

The change does not alter a name that it only mentions, uses or makes \
demands about. If it says that something stays as it is, or that nothing of \
a kind changes, those names are not altered. A name that is new with the \
change is not in the list of names: leave it out."""

NAMES_SYSTEM = """\
You are given one requirement for a software system, and the names that the \
code of the system declares, each with what the code says of it.

Give the names that the requirement is about:
- the names of the things that it mentions, also when it calls them by \
other words;
- the names of the things that the system would have to use to do what the \
requirement demands.

Give each name exactly as the list has it."""

# The model is asked what the rule needs, thing by thing, and of each what
# the code says of it. Four other forms of the question were tried on the
# real project's changes (2026-12-09):
# - a list of what the code fixes: an empty list in 7 answers of 8;
# - symbol by symbol: it wrote that only the orchestrator has the tool that
#   delegates and still that the code "fixes nothing", because it took the
#   question for "does the code make this happen";
# - the things needed, then a list of formulas: the right reason in 6
#   answers of 8, and in 2 of them a formula with names of its own
#   ("has_tool publishing route_to_agent"), which cannot be used. So each
#   thing now names the symbol that says it, and (not symbol) is taken when
#   its formula cannot be read;
# - each thing "allowed: yes, no or not said": on the three changes that
#   can be built, 7 rules were found against the code, each for something
#   that the change itself adds ("the skill has no such step"), although the
#   question said that this is no "no". So what the change alters is now
#   asked first, once, and a thing that rests on it is left out by the tool.
CODE_SYSTEM = """\
You are given one requirement of a change to a software system, the symbols \
that its formula is written in, what the change alters in the code, and \
what the code of the system says, as it is before the change: the names \
that it declares, how they are connected, and facts from its comments.

Think of a run of the system in which the requirement applies. What has to \
happen in it so that the requirement is obeyed? Give one entry for each thing:
- who: the one who has to do it.
- does: what they have to do.
- by: the name from the code that they would do it with, or none.
- symbol: the symbol of the list that says that this thing happens, or none.
- code: what the code, as it is given, says of this thing. One of:
  "allows it": the code lets them do it.
  "no means for it": they do not have the tool, the skill or the right that \
it takes, and the code gives the complete list of what they have.
  "refuses it": the code refuses or prevents it in the situation of the \
requirement.
  "limit too low": a limit of the code is lower than what the thing takes.
  "does not check it": the code neither prevents it nor makes sure of it.
  "the change brings it": it takes something that the change alters or adds.
  "not said": the entries of the code do not settle it.
- rests_on: for "no means for it", "refuses it" and "limit too low", the \
names of the code that make it impossible: the one who lacks the means and \
the means that is lacking, the tool that refuses, the setting with the \
limit. Otherwise empty.
- because: the entries of the code that settle it (the id of a fact such as \
F12, or a name), and in one sentence how.
- formula: for "no means for it", "refuses it" and "limit too low", what \
the code fixes, as an SMT-LIB boolean expression in prefix notation with \
the listed symbols and no other names: (not a) for something that cannot \
happen, (<= x 12) for a limit. Otherwise none.

Only the code as it is given can make a thing impossible. The requirement \
is no source for that, and neither is what would be sensible."""


def _code_schema(names: list[str]) -> dict:
    """The schema of an answer about one rule; what a thing rests on is one of the rule's names."""
    return {
        "type": "object",
        "properties": {"needs": {"type": "array", "items": {
            "type": "object",
            "properties": {"who": {"type": "string"}, "does": {"type": "string"}, "by": {"type": "string"},
                           "symbol": {"type": "string"},
                           "code": {"type": "string", "enum": OTHER[:1] + IMPOSSIBLE + OTHER[1:]},
                           "rests_on": {"type": "array", "items": {"type": "string", "enum": names}},
                           "because": {"type": "string"}, "formula": {"type": "string"}},
            "required": ["who", "does", "by", "symbol", "code", "rests_on", "because", "formula"],
            "additionalProperties": False}}},
        "required": ["needs"],
        "additionalProperties": False,
    }


def said(change_dir: Path) -> str:
    """What a change says of itself: its proposal, and what its spec files say before their requirements."""
    texts = []
    proposal = change_dir / "proposal.md"
    if proposal.exists():
        texts.append(proposal.read_text(encoding="utf-8").strip())
    for spec in sorted(change_dir.glob("specs/*/spec.md")):
        before = re.split(r"(?m)^## \w+ Requirements\s*$", spec.read_text(encoding="utf-8"))[0].strip()
        if before:
            texts.append(before)
    return "\n\n".join(texts)[:SAYS_LIMIT]


def _entry(entry: dict, value: bool = False) -> str:
    """One name of the catalog as a prompt shows it."""
    return (f"- {entry['name']} ({entry['kind']}{', ' + entry['is'] if entry.get('is') else ''})"
            + (f", value {entry['value']}" if value and "value" in entry else "")
            + (f": {entry['says']}" if entry.get("says") else ""))


def altered(llm: LLM, says: str, catalog: dict, samples: int = 8, temperature: float = 0.7) -> list[dict]:
    """The names of the catalog that the change says it alters: [{"name", "quote", "how", "support"}]. LLM.

    An entry counts only if its quote is in the change's own text. A name is
    taken when enough of the answers give it.
    """
    if not says.strip():
        return []
    known = list(dict.fromkeys(entry["name"] for entry in catalog["names"]))  # an agent and a skill can share one
    schema = {"type": "object", "properties": {"alters": {"type": "array", "items": {
        "type": "object",
        "properties": {"name": {"type": "string", "enum": known}, "quote": {"type": "string"},
                       "how": {"type": "string"}},
        "required": ["name", "quote", "how"], "additionalProperties": False}}},
        "required": ["alters"], "additionalProperties": False}
    listing = "\n".join(_entry(entry) for entry in catalog["names"])
    answers = llm.ask(ALTERS_SYSTEM, f"The names:\n{listing}\n\nWhat the change says of itself:\n{says}",
                      schema, samples=samples, temperature=temperature)
    words = plain(says)
    given: dict[str, list[dict]] = {}
    for answer in answers:
        seen = set()
        for entry in answer["alters"]:
            if entry["name"] not in seen and plain(entry["quote"]) and plain(entry["quote"]) in words:
                seen.add(entry["name"])
                given.setdefault(entry["name"], []).append(entry)
    return [{"name": name, "quote": given[name][0]["quote"], "how": given[name][0]["how"],
             "support": f"{len(given[name])}/{samples}"}
            for name in known if len(given.get(name, [])) >= NAMES_SHARE * samples]


def knowledge(catalog: dict, names: set[str]) -> str:
    """What the catalog says about `names`: the entries, their connections in full, and the facts about them."""
    lines = ["Names:"] + [_entry(entry, value=True) for entry in catalog["names"] if entry["name"] in names]
    # A connection is shown from both ends, each time with all that is tied
    # there: "has no other tool" is what most findings rest on.
    outgoing: dict[tuple, list[str]] = {}
    incoming: dict[tuple, list[str]] = {}
    for connection in catalog["connections"]:
        outgoing.setdefault((connection["from"], connection["link"]), []).append(connection["to"])
        incoming.setdefault((connection["link"], connection["to"]), []).append(connection["from"])
    tied = [f"- {source} {link}: {', '.join(targets)} (these and no others)"
            for (source, link), targets in outgoing.items() if source in names]
    tied += [f"- {link} {target}: only {', '.join(sources)}"
             for (link, target), sources in incoming.items() if target in names]
    if tied:
        lines += ["", "Connections:"] + tied
    facts = [fact for fact in catalog["facts"] if names & set(fact["about"])]
    if facts:
        lines += ["", "Facts from the comments of the code:"]
        lines += [f"- {fact['id']} ({fact['source']}): {fact['text']}" for fact in facts]
    return "\n".join(lines)


def _ask_names(llm: LLM, rule: dict, catalog: dict, samples: int, temperature: float) -> list[str]:
    """The names of the catalog that the rule is about: those that enough of the answers give. LLM."""
    known = list(dict.fromkeys(entry["name"] for entry in catalog["names"]))
    schema = {"type": "object", "properties": {"names": {"type": "array", "items": {"type": "string", "enum": known}}},
              "required": ["names"], "additionalProperties": False}
    listing = "\n".join(_entry(entry) for entry in catalog["names"])
    answers = llm.ask(NAMES_SYSTEM, f"The names:\n{listing}\n\nThe requirement:\n{rule['text']}",
                      schema, samples=samples, temperature=temperature)
    given = [name for answer in answers for name in set(answer["names"])]
    return [name for name in known if given.count(name) >= NAMES_SHARE * samples]


def _facts_of(vocab: Vocabulary, answer: dict, changes: set[str], agents: set[str]) -> dict:
    """The facts in logic that one answer gives: one for each thing that the code makes impossible.

    changes  the names that the change alters. A thing is left out if it
             rests on one of them. Somebody who has no means for a thing is
             also left out if the change alters them or the means. But a
             tool that refuses, or a limit, stays whoever meets it: that the
             change gives an agent a new tool does not open a guard.
    agents   the names of the catalog that are agents

    The formula of the entry is taken if it can be read. If not, and the
    entry names a yes/no symbol, the fact is that the symbol is never true.
    """
    facts = []
    for need in answer["needs"]:
        if need["code"] not in IMPOSSIBLE:
            continue
        if need["code"] == "no means for it":
            actors = f"{need['who']} {need['by']}"
            if any(name in need["rests_on"] or re.search(rf"(?<![\w.-]){re.escape(name)}(?![\w-])", actors)
                   for name in changes):
                continue
        elif (changes - agents) & set(need["rests_on"]):
            continue
        formula = need["formula"].strip()
        try:
            _fact_formula(vocab, formula)
        except ValueError:
            if not z3.is_bool(vocab.variables.get(need["symbol"].strip())):
                continue
            formula = f"(not {need['symbol'].strip()})"
        facts.append({"text": f"{need['who']} cannot {need['does']} ({need['code']}): {need['because']}",
                      "formula": formula, "rests_on": need["rests_on"]})
    return {"facts": facts}


def _verdict(vocab: Vocabulary, rule: dict, answers: list[dict], samples: int,
             changes: set[str] = frozenset(), agents: set[str] = frozenset()) -> tuple[str, list[dict]]:
    """What the solver says of one rule, given the model's answers about the code: (verdict, facts). Z3.

    "against the code"  the rule applies in a situation that the code allows
                        and cannot be obeyed in any; the facts are then only
                        those that are needed for that
    "never applies"     the code allows no situation in which it applies
    "fine"              it can be obeyed
    "nothing known"     the answers agree on nothing about its symbols
    """
    answers = [_facts_of(vocab, answer, set(changes), set(agents)) for answer in answers]
    facts = _agreed_facts(vocab, answers, samples)
    if not facts:
        return "nothing known", []
    # _agreed_facts keeps the text and the formula of a fact; what it rests on is looked up again.
    rests = {fact["formula"].strip(): fact["rests_on"] for answer in answers for fact in answer["facts"]}
    for fact in facts:
        fact["rests_on"] = rests.get(fact["formula"], rests.get(fact["formula"][1:-1].strip(), []))
    compiled = vocab.rule(rule)
    formulas = [vocab.parse(fact["formula"]) for fact in facts]
    if vocab.impossible([compiled.antecedent] + formulas):
        return "never applies", facts
    if not vocab.impossible([compiled.antecedent, compiled.consequent] + formulas):
        return "fine", facts
    # The facts that are needed: one is left out if the rule cannot be obeyed without it either.
    needed = list(range(len(facts)))
    for index in range(len(facts)):
        rest = [formulas[other] for other in needed if other != index]
        if vocab.impossible([compiled.antecedent, compiled.consequent] + rest):
            needed.remove(index)
    return "against the code", [facts[index] for index in needed]


def against(llm: LLM, models: list[dict], changed: list[set[str]], catalog: dict, says: str = "",
            samples: int = 8, temperature: float = 0.7) -> list[dict]:
    """The rules of a change that demand what the code does not allow, as findings.

    models   the formal models of the change: one for its document, or one
             for each part of a large project. Every one holds its rules.
    changed  for each model, the ids of the rules that the change added or modified
    says     what the change says of itself (`said`)

    Each model gets "code_alters", the names that the change alters, and
    "code_rules", what was found for every rule: its id, the names it is
    about, the facts of the code about its symbols (text, formula, support,
    rests_on) and the verdict. A finding is {"type": "code", "rules": [id],
    "code_facts": [...], "names": [...], "model": the index of the first
    model that has it}, and for a change in parts "parts": "5/24", found in
    5 of the 24 parts.
    """
    alters = altered(llm, says, catalog, samples, temperature)
    changes = {entry["name"] for entry in alters}
    agents = {entry["name"] for entry in catalog["names"] if entry["kind"] == "agent"}
    brought = "\n".join(f"- {entry['name']}: {entry['how']}" for entry in alters) or "- nothing of the names below"
    items = []  # (index of the model, vocabulary, rule, the symbols of its formula)
    for index, (formal, ids) in enumerate(zip(models, changed)):
        vocab = Vocabulary(formal["symbols"])
        for rule in formal["rules"]:
            if rule["id"] in ids:
                try:  # a rule without a formula that parses is not checked
                    compiled = vocab.rule(rule)
                except (ValueError, KeyError):
                    continue
                items.append((index, vocab, rule,
                              vocab.symbols_in(compiled.antecedent) | vocab.symbols_in(compiled.consequent)))

    def ask(item: tuple) -> tuple[list[str], list[dict]]:
        index, _, rule, symbols = item
        names = _ask_names(llm, rule, catalog, samples, temperature)
        if not names:
            return [], []
        listing = _symbol_list([symbol for symbol in models[index]["symbols"] if symbol["name"] in symbols])
        user = (f"What the change alters in the code:\n{brought}\n\n"
                f"What the code says:\n{knowledge(catalog, set(names))}\n\n"
                f"The symbols:\n{listing}\n\nThe requirement:\n{rule['id']}: {rule['text']}")
        return names, llm.ask(CODE_SYSTEM, user, _code_schema(names), samples=samples, temperature=temperature)

    with ThreadPoolExecutor(max_workers=32) as pool:  # LLM calls only; Z3 below
        asked = list(pool.map(ask, items))
    for formal in models:
        formal["code_alters"], formal["code_rules"] = alters, []
    merged: dict[str, dict] = {}
    for (index, vocab, rule, _), (names, answers) in zip(items, asked):
        verdict, facts = (_verdict(vocab, rule, answers, samples, changes, agents) if answers
                          else ("nothing known", []))
        models[index]["code_rules"].append({"rule": rule["id"], "names": names, "facts": facts, "verdict": verdict})
        if verdict == "against the code":
            finding = merged.setdefault(rule["id"], {"type": "code", "rules": [rule["id"]], "code_facts": facts,
                                                     "names": names, "model": index, "found": 0})
            finding["found"] += 1
    for finding in merged.values():
        found = finding.pop("found")
        if len(models) > 1:
            finding["parts"] = f"{found}/{len(models)}"
    return list(merged.values())
