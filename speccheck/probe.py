"""Ask the LLM small questions that double-check what it decided earlier (step 6 of formalize.py).

The earlier steps keep what most answers of one model say, and those answers often
repeat one mistake. So here the model gets a smaller question: about one requirement,
two requirements, or two numbers. Each is asked `samples` times (8 by default), and we
count the answers:

    "WHEN the failed attempts reach 5, lock the account"    translated as: exactly 5
    another reading:  5 or more
    question:         "6 attempts, account not locked: which reading do the words mean,
                       A, B, or either?"
    result:           if the translation gets half of the answers or fewer, the rule is
                      reported as ambiguous

formalize.formalize calls these in this order (plan.md 5.6 has an example of each):

    ask_about_each_rule          one rule: its reading, its link, a fact it contradicts
    ask_part_of_count            is one count a part of another? (first: its facts change
                                 what the others find)
    ask_demands_together         can what two rules demand both be the case?
    ask_conditions_together      can the conditions of two rules that clash both hold?
    ask_demand_meets_condition   does what one rule demands make another rule apply?
    ask_same_thing               do two rules that clash speak of the same thing? (specs
                                 about runs only)
    ask_clash_in_words           do two rules that clash do so as they're written?

The answers go into formal.json (plan.md section 6 lists the keys). In a spec about
whole runs ("situation": "run") the prompts speak of a run, not a snapshot
(_worded_for_situation), and `ask_demands_together` and `ask_conditions_together` also
ask about two rules that react to two different events.
"""

import itertools
import re
from collections import Counter
from typing import NamedTuple

import z3

from .checks import Switches, analyze, is_doubtful, more_than_half
from .llm import LLM, TEXT, array_schema, in_threads, object_schema
from .logic import Vocabulary, describe, descriptions_of


class Question(NamedTuple):
    """One question that `ask_about_each_rule` asks, and where its answers are stored."""

    # The instructions: QUESTION_SYSTEM (another reading), LINK_SYSTEM (a link),
    # OUTCOMES_SYSTEM (a link that only renames, see _renamed) or FACT_SYSTEM (a fact).
    system: str
    schema: dict               # the form of the answer
    prompt: str                # the requirement, the readings or the situation, as the LLM sees them
    answers: int               # how many answers to draw
    # Where the answers go: a situation of another reading, or the "check" of a link or a fact.
    record: dict
    translation_first: bool | None  # for a reading: is the translation shown as reading A? (otherwise None)


# Answers drawn for each question, unless the caller passes another count
# (`samples`). For a reading they're spread over its situations and the two orders.
ANSWERS = 8
# At most this many other readings are tried for each rule.
MAX_READINGS = 3
# The words that give a value as an example: "a change name like add-user-auth" (_examples).
EXAMPLE = re.compile(r"\b(?:like|such as|e\.g\.|for example|for instance)[,:]?\s+", re.IGNORECASE)
# `ask_demands_together` asks about at most this many pairs of rules, the first ones in the
# document (pairs with a rule of a change go first). The six-rule specs of the
# evaluation have 2 to 5 pairs each; a part of a real project has 200. The report
# says how many pairs were left out.
MAX_PAIRS = 40
# `ask_part_of_count`, `ask_conditions_together`, `ask_demand_meets_condition`, `ask_same_thing`
# and `ask_clash_in_words` each ask at most this many questions for a document. Only
# `ask_demand_meets_condition` comes near it: 200 is enough for every part of the real
# project, where a limit of 40 would leave out one question in three.
MAX_QUESTIONS = 200

READINGS_SYSTEM = """\
You look for other ways to read ONE requirement. You get the requirement, the \
symbols of a formal model, and the reading the requirement was given so far, \
in words and in logic.

People do not always take the same meaning from the same words. Give the two \
or three most plausible other readings, even when the requirement seems clear \
to you: each one is checked against the words afterwards, and a reading the \
words do not support does no harm. Look first at the words that decide what \
applies to what:
- "if", "only", "unless": a reading in which the word covers a different part \
of the sentence (all of it, or only the last part);
- "and", "or": a reading in which they group the conditions differently;
- a boundary (exactly, at least, more than, within, between, after): a reading \
with the boundary value included or excluded.

Each reading must be one a developer could defend from the words alone. Use \
only the symbols that the reading so far uses: other readings of the same \
words, not readings about other facts.

Write each reading like the given one: reading (one sentence), antecedent and \
consequent as SMT-LIB boolean expressions over the listed symbols, in prefix \
notation: (and a b), (or a b), (not a), (=> a b), (= x 5), (>= x 5), true. \
Compare an Enum symbol with one of its values like this: (= state closed)."""

READINGS_SCHEMA = object_schema(readings=array_schema(object_schema(reading=TEXT, antecedent=TEXT, consequent=TEXT)))

QUESTION_SYSTEM = """\
You get ONE requirement, two readings of it, and one concrete situation in \
which the two readings disagree: one says the situation obeys the \
requirement, the other says it breaks it.

Do the words of the requirement, read exactly as written, decide which \
reading is meant? Answer:
- A: the words support reading A, not reading B.
- B: the words support reading B, not reading A.
- either: a careful reader could take the words either way.

The situation is a list of facts, each marked TRUE or FALSE, or given a \
value. A fact marked FALSE is not the case. Facts that are not listed may be \
either way.

First give the reason in one or two sentences, then the answer."""

QUESTION_SCHEMA = object_schema(reason=TEXT, answer={"enum": ["A", "B", "either"]})

LINK_SYSTEM = """\
You decide what ONE requirement implies. You get the requirement and a \
situation in which it applies.

Assume that the system does everything the requirement demands, with its \
words read exactly as written, in their plain meaning. Could all the listed \
facts then still be true?

The situation is a list of facts, each marked TRUE or FALSE, or given a \
value. A fact marked FALSE is not the case.

Answer:
- possible: the requirement can be fully obeyed while all the facts are true.
- impossible: obeying the requirement, as written, rules out these facts.
- unclear: the words can reasonably be read both ways.

First give the reason in one or two sentences, then the answer."""

LINK_SCHEMA = object_schema(reason=TEXT, answer={"enum": ["possible", "impossible", "unclear"]})

FACT_SYSTEM = """\
You decide whether ONE requirement agrees with a statement that was assumed \
to hold in every situation of the system the requirement is about.

Read the requirement exactly as written, in its plain meaning. Answer:
- agrees: the statement can hold in every situation the requirement is about.
- contradicts: the words of the requirement show situations in which the \
statement is false.
- unclear: the words can reasonably be read both ways.

First give the reason in one or two sentences, then the answer."""

FACT_SCHEMA = object_schema(reason=TEXT, answer={"enum": ["agrees", "contradicts", "unclear"]})


OUTCOMES_SYSTEM = """\
You get two statements, A and B, about ONE snapshot of a software system. \
Each is a list of facts, each marked TRUE or FALSE, or given a value. A fact \
marked FALSE is not the case.

Can A and B both hold in the same snapshot? Judge only by what the facts \
mean, as their descriptions say. Answer:
- impossible: A and B exclude each other by their meaning (a lamp cannot be \
lit and dark at once; if every drawer is shut, the top drawer is not open).
- possible: both can hold together (a form can be signed and also dated), \
even if a system would rarely do both. This is also the answer when one of \
them would usually cause, need or leave a trace of the other, or of its \
opposite: do not assume how the system works, or that anything succeeds or is \
written down (a letter can be sent back unopened with no note made of it; a \
pot can be hot although nobody lit the stove today). And it is the answer \
when A and B can be about two different things: two objects, a limit and \
what happened, all of one kind and some of another (a jar can be made for 40 \
marbles and hold none; every window upstairs can be shut while one downstairs \
is open). If one statement alone looks like something no system would do, \
that is no reason: judge only whether the two exclude each other.
- unclear: the descriptions can reasonably be read both ways.

First give the reason in one or two sentences, then the answer. If the answer \
is impossible, also write the fact that excludes the two as one plain \
sentence ("A lamp cannot be lit and dark at once."); otherwise leave "fact" \
empty."""

OUTCOMES_SCHEMA = object_schema(reason=TEXT, answer={"enum": ["possible", "impossible", "unclear"]}, fact=TEXT)


def ask_about_each_rule(llm: LLM, formal: dict, vocab: Vocabulary, symbol_list: str,
             temperature: float, keep_answers: bool = False, samples: int = ANSWERS) -> None:
    """Ask three questions about each requirement (plan.md 5.6, checks 1 to 3).

    - Is the translation the only reading of the words? The model proposes other
      readings, and for one that differs it's shown a situation where the two differ.
      If the translation gets half of the answers or fewer, the rule is reported as
      ambiguous (checks.settled). A reading that differs only on values the rule
      doesn't give isn't asked about ("a file like setup.exe": _examples).
    - Does the rule demand what a link about it claims ("removing the record means that
      it is no longer kept")? The link stays if most answers say so.
    - Does the rule agree with a voted fact that makes it impossible to obey? The fact
      is left out if most answers say that the rule contradicts it.

    This adds "probes" to the rules, and a "check" to the links and facts asked about.
    `symbol_list` is the symbol list the other steps show; `keep_answers` also stores
    every answer with its reason, and the proposed readings, for the experiments.
    """
    descriptions = descriptions_of(formal)
    text_of = {rule["id"]: rule["text"] for rule in formal["rules"]}
    agreed = [rule for rule in formal["rules"] if rule["status"] == "accepted"]
    split = [rule for rule in formal["rules"]
             if rule["status"] == "ambiguous" and "alternative" in rule]
    # formal["background"] holds both kinds of assumed fact. A voted fact
    # (formalize._agreed_facts) has an id, a text and a formula. A link
    # (formalize._links) also has "restates", the id of the rule it restates,
    # and the agreed restatement itself, which the question about a link needs:
    #     {"id": "F1", "restates": "D2",
    #      "formula": "(=> (and deletion_confirmed property_record_removed)
    #                      (not property_record_retained_in_db))",
    #      "antecedent": "deletion_confirmed",
    #      "consequent": "(not property_record_retained_in_db)", ...}
    links = [fact for fact in formal["background"] if "restates" in fact]
    # Z3 picks only situations that the voted facts allow, so they're realistic
    # (a record isn't both removed and kept). The links stay out: they're what
    # the question about a link tests.
    voted = {fact["id"]: fact for fact in formal["background"] if "restates" not in fact}
    facts = [vocab.parse(fact["formula"]) for fact in voted.values()]

    # Other readings, from the LLM, of the rules whose translations agreed. (For a
    # rule whose translations split, the other reading is the second group.)
    def readings_of(rule: dict) -> list[dict]:
        prompt = (f"Symbols:\n{symbol_list}\n\nRequirement {rule['id']}:\n{rule['text']}\n\n"
                  f"Its reading so far: {rule['reading']}\n"
                  f"In logic: antecedent {rule['antecedent']}, consequent {rule['consequent']}")
        answers = llm.ask(READINGS_SYSTEM, prompt, READINGS_SCHEMA)
        return answers[0]["readings"][:MAX_READINGS] if answers else []

    proposals = in_threads(readings_of, agreed)

    # With Z3: drop the readings that mean the same as the translation, or the same
    # on the rule's own example, and pick the situations to ask about.
    for rule, proposed in zip(agreed, proposals):
        rule["probes"] = _other_readings(vocab, rule, proposed, facts, same_symbols=True,
                                         examples=_examples(rule["text"], formal["symbols"]))
        if keep_answers:
            rule["proposed_readings"] = proposed
    for rule in split:
        rule["probes"] = _other_readings(vocab, rule, [rule["alternative"]], facts, same_symbols=False)
    questions: list[Question] = []
    for rule in agreed + split:
        for probe in rule["probes"]:
            # The answers are spread over the situations and the two orders.
            share = max(1, samples // (2 * len(probe["situations"]))) if probe["situations"] else 0
            for situation in probe["situations"]:
                for translation_first in (True, False):
                    prompt = _pair_prompt(rule, probe, situation, translation_first, descriptions)
                    questions.append(Question(QUESTION_SYSTEM, QUESTION_SCHEMA, prompt, share,
                                              record=situation, translation_first=translation_first))
    rule_of = {rule["id"]: rule for rule in formal["rules"]}
    for link in links:
        when = _link_situation(vocab, link, facts)
        if when is not None:
            link["check"] = {"when": when}
            prompt = (f"Requirement:\n{text_of[link['restates']]}\n\n"
                      f"Situation:\n{describe(when, descriptions)}")
            questions.append(Question(LINK_SYSTEM, LINK_SCHEMA, prompt, samples,
                                      record=link["check"], translation_first=None))
        # A link that only renames (_renamed) is also asked about with both
        # symbols in view: can the one hold and the other not?
        apart = _renamed(vocab, rule_of[link["restates"]], link)
        if apart:
            own, other = apart
            link.setdefault("check", {})["renames"] = {"own": own, "other": other}
            prompt = (f"Statement A:\n{describe(own, descriptions)}\n\n"
                      f"Statement B:\n{describe(other, descriptions)}")
            questions.append(Question(_worded_for_situation(OUTCOMES_SYSTEM, formal), OUTCOMES_SCHEMA, prompt, samples,
                                      record=link["check"]["renames"], translation_first=None))
    # With Z3: the voted facts that make a requirement impossible to obey.
    voted_formulas = {fact_id: vocab.parse(fact["formula"]) for fact_id, fact in voted.items()}
    suspects: dict[str, dict] = {}  # fact id -> the first rule it contradicts
    for rule in formal["rules"]:
        if rule.get("status") != "rejected":
            for fact_id in _contradicting_facts(vocab, vocab.rule(rule), voted_formulas):
                suspects.setdefault(fact_id, rule)
    for fact_id, rule in suspects.items():
        voted[fact_id]["check"] = {"against": rule["id"]}
        prompt = f"Requirement:\n{rule['text']}\n\nStatement:\n{voted[fact_id]['text']}"
        questions.append(Question(FACT_SYSTEM, FACT_SCHEMA, prompt, samples,
                                  record=voted[fact_id]["check"], translation_first=None))

    # Ask the questions of all three kinds at once.
    def ask(question: Question) -> list[dict]:
        return llm.ask(question.system, question.prompt, question.schema, question.answers, temperature)

    replies = in_threads(ask, questions)
    for question, answers in zip(questions, replies):
        question.record.setdefault("replies", []).append((question.translation_first, answers))

    # Count the answers, and decide about the links and facts.
    for rule in agreed + split:
        for probe in rule["probes"]:
            _decide_reading(probe, keep_answers)
    # A link is used only when most answers say "impossible" (or none came back).
    for link in links:
        if "check" in link:
            confirmed = True
            if "when" in link["check"]:
                counts = _count(link["check"], LINK_SCHEMA, keep_answers)
                total = sum(counts.values())
                confirmed = not total or more_than_half(counts["impossible"], total)
            # A link that only renames: the two symbols must be one thing, so most
            # answers must say that the one can't hold without the other.
            if "renames" in link["check"]:
                counts = _count(link["check"]["renames"], OUTCOMES_SCHEMA, keep_answers)
                total = sum(counts.values())
                confirmed = confirmed and (not total or more_than_half(counts["impossible"], total))
            link["check"]["verdict"] = "confirmed" if confirmed else "rejected"
    # A voted fact already has a majority behind it, so it's left out only when
    # most answers say the requirement contradicts it.
    for fact_id in suspects:
        counts = _count(voted[fact_id]["check"], FACT_SCHEMA, keep_answers)
        rejected = more_than_half(counts["contradicts"], sum(counts.values()))
        voted[fact_id]["check"]["verdict"] = "rejected" if rejected else "confirmed"


def _other_readings(vocab: Vocabulary, rule: dict, proposed: list[dict], facts: list,
                    same_symbols: bool, examples: list[tuple[str, str]] = ()) -> list[dict]:
    """Return the proposed readings that differ from the translation, each with its situations.

    A reading gets up to two situations: one where the translation is obeyed and the
    reading broken, and one the other way round, if there is one.

    same_symbols  keep only readings over the translation's own symbols. A reading with
                  other symbols usually borrows a condition from another requirement
                  ("only if the order is not canceled"), and the answers would then be
                  about that requirement.
    examples      the values that the rule gives as examples (_examples). A reading that
                  agrees with the translation whenever a symbol has such a value is dropped:
                  "a change name like add-user-auth" read as "any name of that form" differs
                  only on names that the words don't give, and the logic can only list them.
    """
    translation = vocab.rule(rule)
    kept, kept_rules = [], []
    for reading in proposed:
        try:
            other = vocab.rule({"id": rule["id"], **reading})
        except (ValueError, KeyError):
            continue  # unknown symbol or malformed formula
        if same_symbols and not vocab.symbols_in(other.formula) <= vocab.symbols_in(translation.formula):
            continue  # a reading about other facts
        if vocab.same_meaning(translation, other):
            continue  # means the same as the translation
        if _same_on_example(vocab, translation, other, examples):
            continue  # means the same for the rule's own example
        if any(vocab.same_meaning(other, earlier) for earlier in kept_rules):
            continue  # means the same as a reading already kept
        relevant = vocab.symbols_in(translation.formula) | vocab.symbols_in(other.formula)
        situations = []
        for translation_obeyed in (True, False):
            differ = ([translation.formula, z3.Not(other.formula)] if translation_obeyed
                      else [z3.Not(translation.formula), other.formula])
            model = vocab.model(differ + facts)
            if model is None:
                model = vocab.model(differ)  # the facts rule it out; ask anyway
            if model is not None:
                situations.append({"when": vocab.witness(model, relevant),
                                   "translation_says": "obeyed" if translation_obeyed else "broken"})
        kept_rules.append(other)
        kept.append({"reading": reading["reading"], "antecedent": reading["antecedent"],
                     "consequent": reading["consequent"], "situations": situations})
    return kept


def _examples(text: str, symbols: list[dict]) -> list[tuple[str, str]]:
    """Return the (symbol, value) pairs whose value the text gives as an example:

        "WHEN a change name like add-user-auth is validated"   [("change_name", "add_user_auth")]
        "WHEN a payment such as a card payment is declined"    [("payment_method", "card")]

    A value matches one to four words after "like", "such as", "e.g.", "for example" or
    "for instance", with a leading "a", "an" or "the" skipped, as formalize._repair_symbols
    makes a word of them, or as the spelling the value says it stands for.
    """
    def word(name: str) -> str:  # as formalize._repair_symbols has it: "add-user-auth" -> add_user_auth
        return re.sub(r"[^A-Za-z0-9_]", "_", name).strip("_").lower()

    found = []
    for match in EXAMPLE.finditer(" ".join(text.split())):
        after = match.string[match.end():].split()
        if after and after[0].lower() in ("a", "an", "the"):
            after = after[1:]
        candidates = {" ".join(after[:count]).strip("`'\".,;:()") for count in range(1, 5)}
        for symbol in symbols:
            spellings = symbol.get("spellings", {})
            found += [(symbol["name"], value) for value in symbol.get("values", [])
                      if spellings.get(value, value) in candidates
                      or (value not in spellings and value.lower() in map(word, candidates))]
    return found


def _same_on_example(vocab: Vocabulary, translation, other, examples: list[tuple[str, str]]) -> bool:
    """Return True if Z3 proves that the two readings agree whenever a symbol of the translation has
    one of the example values (_examples): they differ only for values the words don't give."""
    used = vocab.symbols_in(translation.formula)
    return any(name in used and vocab.implies([vocab.parse(f"(= {name} {value})")],
                                              translation.formula == other.formula)
               for name, value in examples)


def _pair_prompt(rule: dict, probe: dict, situation: dict, translation_first: bool,
                 descriptions: dict) -> str:
    """Return the question about another reading in one situation: the requirement, readings A and B, the facts."""
    says = situation["translation_says"]
    translation = (rule["reading"], rule["antecedent"], rule["consequent"], says)
    other = (probe["reading"], probe["antecedent"], probe["consequent"],
             "broken" if says == "obeyed" else "obeyed")
    first, second = (translation, other) if translation_first else (other, translation)

    def block(label: str, reading: tuple) -> str:
        sentence, antecedent, consequent, verdict = reading
        return (f"Reading {label}: {sentence} [in logic: {antecedent} => {consequent}]\n"
                f"In the situation below, reading {label} says the requirement is {verdict}.")

    return (f"Requirement:\n{rule['text']}\n\n{block('A', first)}\n\n{block('B', second)}\n\n"
            f"Situation:\n{describe(situation['when'], descriptions)}")


def _link_situation(vocab: Vocabulary, link: dict, facts: list) -> dict | None:
    """Return a situation in which the rule applies and the link's claim is false, or None.

    For the link of D2 shown in `ask_about_each_rule`: deletion_confirmed = TRUE,
    property_record_retained_in_db = TRUE. Only the restatement's symbols are used, not
    D2's own property_record_removed: its description ("removed from the active data
    set") is the lenient reading that the link is there to get around.
    """
    restated = vocab.rule({"id": link["restates"], "antecedent": link["antecedent"],
                           "consequent": link["consequent"]})
    broken = [restated.antecedent, z3.Not(restated.consequent)]
    model = vocab.model(broken + facts)
    if model is None:
        model = vocab.model(broken)
    if model is None:
        return None
    return vocab.witness(model, vocab.symbols_in(restated.formula))


def _renamed(vocab: Vocabulary, rule: dict, link: dict) -> tuple[dict, dict] | None:
    """If the link only moves the rule's demand to another symbol, return a case of the two apart.

        rule    "... `shipping.max_parcels` is the integer 20"   (= shipping_max_parcels 20)
        link    the same demand, for the limit of a batch        (= shipping_max_batch_parcels 20)

    The question about a link doesn't show the rule's own symbol, so the model takes the
    one it sees for the one in the requirement, and confirms such a link. A second
    question shows both: "A: shipping_max_parcels = 20. B: shipping_max_batch_parcels =
    21." If the two are one thing, A and B can't both hold. Return A and B, or None when
    the link has another shape.
    """
    own = vocab.rule(rule).consequent
    restated = vocab.parse(link["consequent"])
    own_names, other_names = vocab.symbols_in(own), vocab.symbols_in(restated)
    if len(own_names) != 1 or len(other_names) != 1 or own_names == other_names:
        return None
    (own_name,), (other_name,) = own_names, other_names
    own_symbol, other_symbol = vocab.variables[own_name], vocab.variables[other_name]
    if own_symbol.sort() != other_symbol.sort():
        return None
    if not vocab.impossible([z3.Xor(z3.substitute(own, (own_symbol, other_symbol)), restated)]):
        return None  # not the same demand
    holds = vocab.model([own])
    if holds is None:
        return None
    # A value of the other symbol that breaks the restatement; for a number, the
    # one next to the value of the rule's own symbol (20 and 21).
    near = []
    if z3.is_arith(own_symbol):
        value = holds.eval(own_symbol, model_completion=True)
        near = [[other_symbol == value + step] for step in (1, -1)]
    broken = next((model for model in (vocab.model([z3.Not(restated)] + extra) for extra in near + [[]])
                   if model is not None), None)
    if broken is None:
        return None
    return vocab.witness(holds, own_names), vocab.witness(broken, other_names)


def _decide_reading(probe: dict, keep_answers: bool) -> None:
    """Count the answers about one other reading (checks.settled decides)."""
    counts = {"translation": 0, "other": 0, "either": 0}
    for situation in probe["situations"]:
        for translation_first, replies in situation.pop("replies", []):
            for reply in replies:
                if reply["answer"] == "either":
                    counts["either"] += 1
                # "A" is the translation when it was shown first, else "B" is.
                elif (reply["answer"] == "A") == translation_first:
                    counts["translation"] += 1
                else:
                    counts["other"] += 1
                if keep_answers:
                    situation.setdefault("answers", []).append(
                        {**reply, "translation_first": translation_first})
    probe["answers"] = counts


def _count(check: dict, schema: dict, keep_answers: bool) -> dict:
    """Count the answers to one question about a link or a fact, by choice, and store the counts."""
    replies = [reply for _, answers in check.pop("replies", []) for reply in answers]
    counts = {choice: 0 for choice in schema["properties"]["answer"]["enum"]}
    for reply in replies:
        counts[reply["answer"]] += 1
    check["answers"] = counts
    if keep_answers:
        check["replies"] = replies
    return counts


def _contradicting_facts(vocab: Vocabulary, rule, facts: dict) -> list[str]:
    """Return the ids of voted facts that together make `rule` impossible to obey, none of them to spare.

    facts  fact id -> formula (the voted facts)

    Return [] when the rule can be obeyed somewhere it applies, or never applies.
    """
    obeyed = [rule.antecedent, rule.consequent]
    if vocab.impossible([rule.antecedent]) or not vocab.impossible(obeyed + list(facts.values())):
        return []
    needed = list(facts)
    for fact_id in list(needed):
        others = [other for other in needed if other != fact_id]
        if vocab.impossible(obeyed + [facts[other] for other in others]):
            needed = others  # not needed: the rule is impossible to obey without it
    return needed


# ------------------------------------------ what the six questions below share


def _worded_for_situation(prompt: str, formal: dict) -> str:
    """Return `prompt` worded for the kind of situation the spec is about.

    The prompts speak of one snapshot. For a spec about whole runs ("situation": "run"
    in the formal model), in which things happen one after another, they speak of a run.
    """
    if formal.get("situation") != "run":
        return prompt
    return (prompt
            .replace("ONE snapshot of a software system", "ONE run of a software system")
            .replace("ONE snapshot of that system", "ONE run of that system")
            .replace("in the same snapshot?",
                     "in the same run? A run goes from a request to its end, and what the "
                     "statements say may happen at different times in it."))


class _Tally(NamedTuple):
    """The answers to one prompt of `_ask`, counted."""

    answers: list[dict]
    counts: dict  # how many of them gave each choice of "answer"
    said: dict    # the first answer with the most common choice; {} if no answer came
    kept: dict    # {"replies": answers} when every answer is stored (keep_answers), else {}


def _ask(llm: LLM, system: str, schema: dict, prompts: list[str], samples: int, temperature: float,
         keep_answers: bool) -> list[_Tally]:
    """Ask each prompt `samples` times, all prompts in parallel, and count the answers.

    The six questions below all use this.
    """
    got = []
    for answers in in_threads(lambda prompt: llm.ask(system, prompt, schema, samples, temperature), prompts):
        counts = Counter(dict.fromkeys(schema["properties"]["answer"]["enum"], 0))
        counts.update(reply["answer"] for reply in answers)
        larger = max(counts, key=counts.get)
        said = next((reply for reply in answers if reply["answer"] == larger), {})
        got.append(_Tally(answers, dict(counts), said, {"replies": answers} if keep_answers else {}))
    return got


def _capped(formal: dict, name: str, items: list, limit: int) -> list:
    """Return the first `limit` items, and record in formal[name + "_skipped"] how many were left out."""
    if len(items) > limit:
        formal[f"{name}_skipped"] = len(items) - limit
    return items[:limit]


def _fact_ending(answers: list[dict], choice: str) -> str:
    """Return how a fact's text ends: ": " plus the reason the first `choice` answer gave, or just "."."""
    sentence = next((reply["fact"].strip() for reply in answers
                     if reply["answer"] == choice and reply["fact"].strip()), "")
    return f": {sentence}" if sentence else "."


def _add_fact(formal: dict, text: str, formula: str, support: str, **more) -> None:
    """Add an assumed fact to formal["background"], numbered after the facts already there (F1, F2, ...).

    `more` are its other fields, in the order given ("between", "about", "numbers").
    """
    formal["background"].append({"id": f"F{len(formal['background']) + 1}", "text": text, "formula": formula,
                                 "support": support, **more})


def _first_in_front(pairs: list[tuple], first: set | None) -> list[tuple]:
    """Return the pairs with a rule of `first` in front, each group in its own order (see ask_demands_together)."""
    if not first:
        return pairs
    return sorted(pairs, key=lambda pair: not (pair[0]["id"] in first or pair[1]["id"] in first))


def _only_with_first(pairs: list[tuple], first: set | None) -> list[tuple]:
    """Return the pairs with a rule of `first`, or every pair if there's no `first` (see ask_demand_meets_condition)."""
    return [pair for pair in pairs if not first or pair[0]["id"] in first or pair[1]["id"] in first]


# -------------------------------------------------------- ask_part_of_count
# (asked before the other questions about two rules: its facts can change what they find)

PARTS_SYSTEM = """\
You get two numbers, A and B, from the description of ONE snapshot of a \
software system. Each has a name and a description.

First say in a few words what each number counts, if it counts things that \
happen or exist there: calls that were made, messages that were sent, records \
that were written. Write "nothing" for a number that counts no such things: a \
limit, a setting, a size or an amount that a request asks for, an age, an id.

Then answer how the two are related. Judge only by what the descriptions say:
- a_in_b: both count things, and every single thing that A counts is also \
counted by B (A: the letters posted on Monday. B: the letters posted in that \
week).
- b_in_a: both count things, and every single thing that B counts is also \
counted by A.
- apart: both count things, and no single thing is counted by both (the \
letters posted in a week; the parcels posted in that week).
- other: one of them counts nothing (the letters posted in a week; the most \
letters a box may hold. Or: the letters posted; the letters a customer asked \
to send), or the two count the same things, or they overlap in part, or the \
descriptions do not say. Do not assume how the system works: that one thing \
is done for each of another is no reason (a receipt may be written for each \
letter, and a receipt is still not a letter)."""

PARTS_SCHEMA = object_schema(a_counts=TEXT, b_counts=TEXT, answer={"enum": ["a_in_b", "b_in_a", "apart", "other"]})


def ask_part_of_count(llm: LLM, formal: dict, vocab: Vocabulary, temperature: float,
          keep_answers: bool = False, first: set | None = None, samples: int = ANSWERS) -> None:
    """Ask whether one count is a part of another (plan.md 5.6, check 9).

    "The steps of a run are at most 40" and "water_tray succeeds n times, and the work
    is handed over n times, for any n from 1 to 30" don't fit, but to Z3 the steps, the
    calls and the hand-overs are three unrelated numbers. So for every two whole numbers
    the rules use, the model gets their names and descriptions (no requirement), writes
    what each counts, and says how the two relate. Where more than half of the answers
    call one a part of the other, formal["background"] gets a fact with "about": "parts":
        (and (>= run_steps (+ water_tray_successes soil_checker_handovers))
             (>= water_tray_successes 0) (>= soil_checker_handovers 0))
    A rejected rule takes no part. keep_answers, samples, first: as in `ask_demands_together`; a pair
    belongs to a rule when the rule uses one of its two numbers.
    """
    descriptions = descriptions_of(formal)
    used: dict[str, set] = {}  # a whole number -> the ids of the rules in the checks that use it
    for data in formal["rules"]:
        if data.get("status") == "rejected":
            continue
        for name in vocab.symbols_in(vocab.rule(data).formula):
            if z3.is_int(vocab.variables[name]):
                used.setdefault(name, set()).add(data["id"])
    names = [s["name"] for s in formal["symbols"] if s["name"] in used]
    pairs = list(itertools.combinations(names, 2))
    if first:
        pairs.sort(key=lambda pair: not ((used[pair[0]] | used[pair[1]]) & first))
    pairs = _capped(formal, "part_pairs", pairs, MAX_QUESTIONS)
    prompts = [f"Number A: {a}\n{descriptions[a]}\n\nNumber B: {b}\n{descriptions[b]}" for a, b in pairs]
    asked = _ask(llm, _worded_for_situation(PARTS_SYSTEM, formal), PARTS_SCHEMA,
                 prompts, samples, temperature, keep_answers)
    formal["part_pairs"] = [
        {"numbers": [a, b], "answers": got.counts,
         "counts": [got.said.get("a_counts", "").strip(), got.said.get("b_counts", "").strip()], **got.kept}
        for (a, b), got in zip(pairs, asked)]

    inside: dict[str, list] = {}  # a total -> its parts, each with its votes: (yes, asked)
    apart = set()                 # two numbers that most answers call "apart": nothing is counted by both
    for record in formal["part_pairs"]:
        (a, b), counts, asked = record["numbers"], record["answers"], sum(record["answers"].values())
        if more_than_half(counts["a_in_b"], asked):
            inside.setdefault(b, []).append((a, (counts["a_in_b"], asked)))
        elif more_than_half(counts["b_in_a"], asked):
            inside.setdefault(a, []).append((b, (counts["b_in_a"], asked)))
        elif more_than_half(counts["apart"], asked):
            apart.add(frozenset((a, b)))
    for total, its_parts in inside.items():
        together = []  # parts of which no two overlap: the total is at least their sum
        for part in its_parts:
            if all(frozenset((part[0], other)) in apart for other, _ in together):
                together.append(part)
        # A part that overlaps one of `together` gets a fact of its own: (>= total part).
        for group in [together] + [[part] for part in its_parts if part not in together]:
            numbers = [name for name, _ in group]
            yes, of = min((votes for _, votes in group), key=lambda votes: votes[0] / votes[1])  # the weakest part
            least = f"(+ {' '.join(numbers)})" if len(numbers) > 1 else numbers[0]
            formula = f"(and (>= {total} {least}) " + " ".join(f"(>= {name} 0)" for name in numbers) + ")"
            text = (f"A total and its parts: {total} is at least {' plus '.join(numbers)}. "
                    f"{total}: {descriptions[total]} " + " ".join(f"{name}: {descriptions[name]}" for name in numbers))
            _add_fact(formal, text, formula, f"{yes}/{of}", about="parts", numbers=[total] + numbers)


# ---------- ask_demands_together, ask_conditions_together, ask_demand_meets_condition


def ask_demands_together(llm: LLM, formal: dict, vocab: Vocabulary, temperature: float,
             keep_answers: bool = False, first: set | None = None, samples: int = ANSWERS) -> None:
    """Ask, for two rules that can apply together, whether what they demand can both be the case.

    "Take the price from the balance" became payment_taken and "refuse all payments"
    payment_refused, and to Z3 both can be true. The model gets the two outcomes as facts
    with their descriptions, not the requirements (plan.md 5.6, check 4). Where most
    answers say "impossible", formal["background"] gets a fact with "between", which
    can only add a conflict: (not (and payment_taken payment_refused)).
    formal["outcome_pairs"] gets every pair asked about, with the count of its answers.

    first         the rules whose pairs go first: at most MAX_PAIRS are asked about, and
                  the rules of a change come last in the document
    keep_answers  also store every answer with its reason (for the experiments)
    samples       answers drawn for each pair
    """
    pairs = _capped(formal, "outcome_pairs", _first_in_front(list(_demand_pairs(vocab, formal)), first), MAX_PAIRS)
    _ask_together(llm, formal, pairs, temperature, keep_answers, samples, key="outcome_pairs",
                  system=OUTCOMES_SYSTEM, part="consequent", says="What {} and {} demand cannot both be the case")


# The prompt of `ask_conditions_together`. It says more than OUTCOMES_SYSTEM, the prompt of
# `ask_demands_together`, about what "impossible" may rest on: what a well-behaved system would
# merely prevent ("an out-of-service machine cannot accept a container") isn't impossible.
CONDITIONS_SYSTEM = """\
You get two statements, A and B, about ONE snapshot of a software system and \
its surroundings. Each is a list of facts, each marked TRUE or FALSE, or \
given a value. A fact marked FALSE is not the case. A is the situation in \
which one requirement applies, B the situation in which another applies.

Can A and B both be the case in the same snapshot? Judge only by what the \
facts mean, as their descriptions say. Answer:
- impossible: by the meaning of the words alone, one cannot be true while \
the other is (a candle that was never lit cannot be blown out; a jar cannot \
be both sealed and open).
- possible: both can be the case together. This is also the answer when one \
of them is a state in which the other should not happen, is not allowed, or \
would be unusual. Do not assume that the system or its users prevent \
anything, or that anything succeeds (a lawn can be closed to walkers, and \
someone can still walk on it).
- unclear: the descriptions can reasonably be read both ways.

First give the reason in one or two sentences, then the answer. If the answer \
is impossible, also write the fact that excludes the two as one plain \
sentence ("A candle that was never lit cannot be blown out."); otherwise \
leave "fact" empty."""


def ask_conditions_together(llm: LLM, formal: dict, vocab: Vocabulary, temperature: float,
               keep_answers: bool = False, first: set | None = None, samples: int = ANSWERS) -> None:
    """Ask, for two rules that clash, whether their conditions can both hold.

    "WHEN tasks.md does not exist THEN proceed without a warning" and "WHEN the agent
    reads tasks.md AND incomplete tasks are found THEN display a warning" clash only
    where a file is read that doesn't exist. The model gets the two conditions as facts,
    without what they say alike, and not the requirements (plan.md 5.6, check 5). Where
    most answers say "impossible", formal["background"] gets a fact with "about":
    "conditions": (not (and <condition of R5> <condition of R7>)). That fact marks a
    conflict proven from the rules alone as doubtful, and a conflict that needs an
    assumed fact isn't found any more (checks.find_conflicts). formal["condition_pairs"]
    gets every pair asked about. first, keep_answers, samples: as in `ask_demands_together`.
    """
    pairs = _capped(formal, "condition_pairs", _first_in_front(list(_condition_pairs(vocab, formal)), first),
                    MAX_QUESTIONS)
    _ask_together(llm, formal, pairs, temperature, keep_answers, samples, key="condition_pairs",
                  system=CONDITIONS_SYSTEM, part="antecedent", says="The conditions of {} and {} cannot both hold",
                  about="conditions")


def _ask_together(llm: LLM, formal: dict, pairs: list[tuple], temperature: float, keep_answers: bool, samples: int,
                  *, key: str, system: str, part: str, says: str, **more) -> None:
    """Ask whether two statements can both be the case, and add a fact where most answers say "impossible".

    What `ask_demands_together` and `ask_conditions_together` share. Each pair comes as (rule, rule,
    statement A, statement B), and formal[key] gets every pair asked about, with the count of its answers.
    The fact says that the `part` of the two rules, "consequent" or "antecedent", can't hold together:
    `says` is its sentence, with the ids of the two rules for the braces, and `more` its other fields.
    """
    descriptions = descriptions_of(formal)
    prompts = [f"Statement A:\n{describe(a, descriptions)}\n\nStatement B:\n{describe(b, descriptions)}"
               for _, _, a, b in pairs]
    asked = _ask(llm, _worded_for_situation(system, formal), OUTCOMES_SCHEMA, prompts, samples, temperature,
                 keep_answers)
    formal[key] = []
    for (first, second, _, _), got in zip(pairs, asked):
        formal[key].append({"rules": [first["id"], second["id"]], "answers": got.counts, **got.kept})
        if more_than_half(got.counts["impossible"], len(got.answers)):
            _add_fact(formal, says.format(first["id"], second["id"]) + _fact_ending(got.answers, "impossible"),
                      f"(not (and {first[part]} {second[part]}))", f"{got.counts['impossible']}/{len(got.answers)}",
                      between=[first["id"], second["id"]], **more)


APPLIES_SYSTEM = """\
You get ONE requirement of a software system, and a statement B about ONE \
snapshot of that system. B is not given: it may be true or false, and you \
have to say which. B is written as a fact marked TRUE or FALSE; B marked \
FALSE says that the fact is not the case.

Only some situations count: those in which the condition of the requirement \
is the case (what comes after WHEN, WHILE or IF; a requirement without such \
a part has no condition, and every situation counts), and in which the \
system has done everything the requirement demands, with its words read \
exactly as written. A situation in which the condition is not the case does \
not count, although the requirement is not broken in it. Must B be true in \
every situation that counts? Answer:
- yes: by the meaning of the requirement's words alone, B is true in every \
situation that counts (if it demands that a letter was answered, a letter \
was received; if it demands that every window is shut, the kitchen window is \
shut).
- no: there can be a situation that counts in which B is false. Look for one \
before you answer. This is also the answer when B would usually come before what \
the requirement demands, or when a system would need B to bring it about. \
Do not assume how the system works, or that anything succeeds (if it demands \
that the gate is open, nobody need have opened it today; if it demands that \
the bell is rung once, the bell need not have been heard).
- unclear: the words can reasonably be read both ways.

First give the reason in one or two sentences, then the answer. If the answer \
is yes, also write what connects the two as one plain sentence ("A letter \
that was answered was received."); otherwise leave "fact" empty.

If the answer is yes, say in "by" what makes B true. "condition": B is true \
as soon as the condition of the requirement is the case, whatever the system \
then does (the condition is that a letter is sent back, and B says that a \
letter arrived). "demand": it takes what the requirement demands (it demands \
that a letter was answered, and B says that a letter was received). If the \
answer is not yes, write "none"."""

APPLIES_SCHEMA = object_schema(reason=TEXT, answer={"enum": ["yes", "no", "unclear"]}, fact=TEXT,
                      by={"enum": ["condition", "demand", "none"]})


def ask_demand_meets_condition(llm: LLM, formal: dict, vocab: Vocabulary, temperature: float,
            keep_answers: bool = False, first: set | None = None, samples: int = ANSWERS) -> None:
    """Ask, for two rules a and b, whether what a demands makes b apply (plan.md 5.6, check 6).

    A contradiction can be a chain. In a late-arrival run with a plan in which a guest
    is checked in:
        R1  "WHEN a call of check_in_guest succeeds in a run with a plan THEN an earlier
             call of ask_manager in the run was approved"
        R4  "WHEN a call of ask_manager is made THEN the run is not a late-arrival run"
    These two don't clash by themselves: nothing says that an approved call was made.
    So the model gets the words of a and one part of b's condition, as a statement B,
    and says whether B must hold wherever a applies and is obeyed. Where most answers
    say "yes", formal["background"] gets a fact with "about": "applies":
    (=> (and <condition of R1> <demand of R1>) ask_manager_called).

    first  the rules of a change: only the pairs with one of them are asked about, so
           that a conflict among the older rules isn't shown as the change's
    """
    descriptions = descriptions_of(formal)
    # Asked only where an answer can add a finding (_demand_condition_pairs).
    pairs = _capped(formal, "apply_pairs", _only_with_first(_demand_condition_pairs(vocab, formal), first),
                    MAX_QUESTIONS)
    prompts = [f"Requirement:\n{a['text']}\n\nStatement B:\n{describe(part, descriptions)}" for a, _, part in pairs]
    asked = _ask(llm, _worded_for_situation(APPLIES_SYSTEM, formal), APPLIES_SCHEMA,
                 prompts, samples, temperature, keep_answers)
    formal["apply_pairs"] = []
    for (a, b, part), got in zip(pairs, asked):
        record = {"rules": [a["id"], b["id"]], "part": part, "answers": got.counts, **got.kept}
        formal["apply_pairs"].append(record)
        if more_than_half(got.counts["yes"], len(got.answers)):
            (name, value), = part.items()
            # Does a's condition alone give B, whatever a demands ("by": what the
            # answers say makes B true)? Then the fact says so. With "(and condition
            # demand) => B" in its place, a situation that b forbids by itself would
            # look like a clash of a and b, since the solver needs a's demand to get
            # B (checks._search).
            by = Counter(reply.get("by") for reply in got.answers if reply["answer"] == "yes")
            given = by["condition"] > by["demand"]
            record["by"] = {"condition": by["condition"], "demand": by["demand"]}
            when = a["antecedent"] if given else f"(and {a['antecedent']} {a['consequent']})"
            text = (f"Where {a['id']} applies{'' if given else ' and is obeyed'}, "
                    f"a part of the condition of {b['id']} holds" + _fact_ending(got.answers, "yes"))
            _add_fact(formal, text, f"(=> {when} {name if value else f'(not {name})'})",
                      f"{got.counts['yes']}/{len(got.answers)}", between=[a["id"], b["id"]], about="applies")


# ----------------------------------------------------------- ask_same_thing


THINGS_SYSTEM = """\
You get two requirements of a software system, A and B, about ONE run of that \
system. A run goes from a request to its end, and many things happen in it: \
several calls are made, several messages are sent. Take a run in which the \
conditions of both requirements are the case (what comes after WHEN, WHILE \
or IF).

Look only at what each requirement demands (what comes after THEN). First \
say in a few words which thing A's demand is about and which thing B's \
demand is about: a call of which tool, which message, which record, which \
item. The conditions do not matter for this: two requirements with two \
different conditions can demand opposite things of the same call. Then \
answer:
- same: the two demands are about the same thing, so the system cannot do \
both (the letter to the bank is signed by the manager; the letter to the bank \
is signed by the clerk. Or: the letter to the bank was approved; no letter to \
the bank is written).
- different: each demand is about a thing of its own, A's about one call or \
item and B's about another, so the system can do both (the letter to the bank \
is signed by the manager; the letter to the court is signed by the clerk).
- unclear: the words can reasonably be read both ways."""

THINGS_SCHEMA = object_schema(a_about=TEXT, b_about=TEXT, answer={"enum": ["same", "different", "unclear"]})


def ask_same_thing(llm: LLM, formal: dict, vocab: Vocabulary, temperature: float,
           keep_answers: bool = False, first: set | None = None, samples: int = ANSWERS) -> None:
    """In a spec about runs, ask whether two rules that clash speak of the same thing.

    One run has many calls, yet "the agent making it" became one fact about the run:
        "WHEN a call of ask_ramp_chief is made THEN the agent making it is the ramp agent"
        "WHEN a call of open_night_shift is made THEN the agent making it is the night agent"
    These clash in every run with both calls. The model gets the words of the two rules
    and names what each demand is about (plan.md 5.6, check 7). No fact comes of it:
    checks._mark_different_things marks the conflict doubtful when more than half of
    the answers say "different". keep_answers, samples, first: as in `ask_demand_meets_condition`.
    """
    if formal.get("situation") != "run":
        return
    pairs = _capped(formal, "thing_pairs", _only_with_first(_thing_pairs(vocab, formal), first), MAX_QUESTIONS)
    prompts = [f"Requirement A:\n{a['text']}\n\nRequirement B:\n{b['text']}" for a, b in pairs]
    asked = _ask(llm, THINGS_SYSTEM, THINGS_SCHEMA, prompts, samples, temperature, keep_answers)
    formal["thing_pairs"] = [
        {"rules": [a["id"], b["id"]], "answers": got.counts,
         "about": [got.said.get("a_about", "").strip(), got.said.get("b_about", "").strip()], **got.kept}
        for (a, b), got in zip(pairs, asked)]


# ------------------------------------------------------- ask_clash_in_words


WORDS_SYSTEM = """\
You check a finding about two requirements of one specification. A program \
works on a simplified form of the requirements, and it found that the two \
cannot both be obeyed in one situation. The simplified form can leave out a \
part of a requirement: a circumstance of its condition ("while the gate is \
closed", "for the second time", "in a night shift"), or a restriction of \
what it demands ("... for a letter that is registered"). So the finding is \
checked against the words.

You get the two requirements as they were written, and the situation. A \
requirement is a rule for every case it names, or an example: one concrete \
case. The situation is a list of facts, each marked TRUE or FALSE, or given \
a value. A fact marked FALSE is not the case. Facts that are not listed may \
be either way.

Fill in, in this order:

- a_says, b_says: what each requirement says as written, in a few words: the \
case it is about, with every circumstance its words name, and what it \
demands there, with every restriction its words name.
- together: for the situation given, what has to happen for A to be obeyed \
as written, what for B, and whether one course of events does both.
- answer:
  - "clash": both are about this situation as written, also if one of them \
only through what the other makes necessary, and no course of events obeys \
both. A general rule and a rule for a special case of it that demands the \
opposite clash: the general rule does not say "unless".
  - "apart": one course of events obeys both as written. The words of one of \
them name a circumstance that the situation does not have, or restrict what \
is demanded to cases or items that the situation does not say this is. Also \
"apart": the situation by itself already breaks one of the two, whatever the \
other demands. Then the two do not clash with each other.
  - "unclear": the words do not decide.

Do not assume how the system works. Judge only what the words say.

Example. A: "WHEN a clerk sends a letter THEN it is never sent unstamped for \
a letter that goes abroad". B: "WHEN mia sends the letter to the town hall \
THEN it is sent unstamped". Situation: mia sends the letter to the town \
hall. A demands a stamp only for a letter that goes abroad, and nothing says \
that this letter does, so sending it unstamped obeys both: "apart". With B \
"WHEN mia sends the letter to Lisbon, which is abroad, THEN it is sent \
unstamped": "clash"."""

WORDS_SCHEMA = object_schema(a_says=TEXT, b_says=TEXT, together=TEXT, answer={"enum": ["clash", "apart", "unclear"]})


def ask_clash_in_words(llm: LLM, formal: dict, temperature: float, keep_answers: bool = False,
          first: set | None = None, samples: int = ANSWERS) -> None:
    """Ask, for a conflict of two rules, whether it holds in the words of the two (plan.md 5.6, check 8).

    A formula can say more than the words of its rule: "it never succeeds for a vehicle
    that is flagged" written as "it never succeeds", or an example "... while the ramp
    is closed" written with the condition of the example before it. So for each conflict
    of two rules that the checks find, and don't doubt, in the formal model as it is now,
    the model gets the words of the two rules and the situation, and says whether they
    clash as written. No fact comes of it: checks._mark_apart marks the conflict doubtful
    when more than half of the answers say "apart". keep_answers, samples, first: as in
    `ask_demand_meets_condition`.
    """
    by_id = {rule["id"]: rule for rule in formal["rules"]}
    descriptions = descriptions_of(formal)
    # words=False: when the model was asked before, those answers mustn't decide what we ask now.
    found = _capped(formal, "word_pairs", [
        finding for finding in analyze(formal, use=Switches(readings=False, words=False))
        if finding["type"] == "conflict" and len(finding["rules"]) == 2 and not is_doubtful(finding)
        and (not first or first & set(finding["rules"]))], MAX_QUESTIONS)

    def shown(finding: dict) -> str:
        a, b = (by_id[name] for name in finding["rules"])
        return (f"Requirement A:\n{a['text']}\n\nRequirement B:\n{b['text']}\n\n"
                "The situation in which the program says they cannot both be obeyed:\n"
                f"{describe(finding['when'], descriptions)}")

    prompts = [shown(finding) for finding in found]
    asked = _ask(llm, WORDS_SYSTEM, WORDS_SCHEMA, prompts, samples, temperature, keep_answers)
    formal["word_pairs"] = [
        {"rules": list(finding["rules"]), "answers": got.counts,
         "said": " ".join(got.said.get("together", "").split()), **got.kept}
        for finding, got in zip(found, asked)]


# ------------------------------------------------------- the pairs to ask about
# As in checks.py, a rejected rule takes no part, and an ambiguous one is taken
# with its first reading.


def _not_rejected(vocab: Vocabulary, formal: dict) -> tuple[list, list[tuple]]:
    """Return the assumed facts and rules that weren't rejected, as formulas and as (rule, compiled rule)."""
    facts = [vocab.parse(fact["formula"]) for fact in formal["background"]
             if fact.get("check", {}).get("verdict") != "rejected"]
    rules = [(data, vocab.rule(data)) for data in formal["rules"] if data.get("status") != "rejected"]
    return facts, rules


def _definite_pairs(vocab: Vocabulary, formal: dict, rules: list[tuple], part: str) -> list[tuple]:
    """Return the pairs of rules whose `part`, "consequent" or "antecedent", is one definite state (_as_facts).

    Each rule of a pair comes as (rule, compiled rule, that state). Two rules that react to two
    different events are left out, unless the spec is about whole runs (such a conflict would be
    doubtful anyway, checks._search).
    """
    usable = []  # (rule dict, compiled rule, the events it reacts to, its part as facts)
    for data, rule in rules:
        state = _as_facts(vocab, getattr(rule, part))
        if state:
            usable.append((data, rule, vocab.events_of(data), state))
    whole_run = formal.get("situation") == "run"
    pairs = []
    for index, (first, a, a_events, a_state) in enumerate(usable):
        for second, b, b_events, b_state in usable[index + 1:]:
            if not whole_run and a_events and b_events and not a_events & b_events:
                continue  # two different events
            pairs.append(((first, a, a_state), (second, b, b_state)))
    return pairs


def _demand_pairs(vocab: Vocabulary, formal: dict) -> list[tuple]:
    """Return the pairs of rules that `ask_demands_together` asks about.

    Each comes as (rule, rule, what one demands, what the other demands). We ask where a
    missing fact could hide a conflict:
    - both rules can apply in one situation that the assumed facts allow;
    - they don't react to two different events, unless the spec is about whole runs
      (such a conflict would be doubtful anyway, checks._search);
    - what they demand shares no symbol, and no fact already says the two exclude each other;
    - what each demands is one definite state of its symbols (_as_facts).
    """
    facts, rules = _not_rejected(vocab, formal)
    pairs = []
    for (first, a, a_demands), (second, b, b_demands) in _definite_pairs(vocab, formal, rules, "consequent"):
        if a_demands.keys() & b_demands.keys():
            continue  # a symbol in common: Z3 sees how the two relate
        if vocab.impossible([a.antecedent, b.antecedent] + facts):
            continue  # they never apply together
        if vocab.impossible([a.consequent, b.consequent] + facts):
            continue  # the facts already say that the two exclude each other
        pairs.append((first, second, a_demands, b_demands))
    return pairs


def _condition_pairs(vocab: Vocabulary, formal: dict) -> list[tuple]:
    """Return the pairs of rules that `ask_conditions_together` asks about.

    Each comes as (rule, rule, what only one condition says, what only the other says).
    We ask about a pair that would be reported as a conflict, and not a doubtful one:
    - both rules can apply in one situation that the assumed facts allow, and can't both
      be obeyed there;
    - they don't react to two different events, unless the spec is about whole runs
      (such a conflict is doubtful anyway, checks._search);
    - each condition is one definite state of its symbols (_as_facts), and says something
      the other doesn't.
    """
    facts, rules = _not_rejected(vocab, formal)
    pairs = []
    for (first, a, a_condition), (second, b, b_condition) in _definite_pairs(vocab, formal, rules, "antecedent"):
        a_only = {name: value for name, value in a_condition.items() if name not in b_condition}
        b_only = {name: value for name, value in b_condition.items() if name not in a_condition}
        if not a_only or not b_only:
            continue  # the same condition, or one is a special case of the other
        if vocab.impossible([a.antecedent, b.antecedent] + facts):
            continue  # they never apply together, as Z3 or the facts already say
        if not vocab.impossible([a.antecedent, b.antecedent, a.consequent, b.consequent] + facts):
            continue  # both can be obeyed there: nothing to doubt
        pairs.append((first, second, a_only, b_only))
    return pairs


def _demand_condition_pairs(vocab: Vocabulary, formal: dict) -> list[tuple]:
    """Return the questions that `ask_demand_meets_condition` asks, as (rule a, rule b, one part of b's condition).

    We ask only where the answer can add a finding or lift a doubt:
    - b's condition is one definite state of its symbols (_as_facts);
    - in some situation where a applies, alone or with one more rule c, the rules can all
      be obeyed and b's condition can hold too, and there a and b, these two alone, clash;
    - the part is a yes/no fact that a neither gives nor excludes: it's no symbol of what
      a demands, and Z3 with the facts can't tell. Each part is a question of its own.
    """
    facts, rules = _not_rejected(vocab, formal)
    # Solvers that are asked many times, with the conditions as assumptions.
    obeyed, allowed = vocab.solver([rule.formula for _, rule in rules] + facts), vocab.solver(facts)

    def possible(solver: z3.Solver, *conditions) -> bool:
        return solver.check(*conditions) == z3.sat

    pairs = []
    for first, a in rules:
        # The situations in which a applies and the rules can all be obeyed:
        # a alone (c is a itself), or a with one more rule.
        situations = [[a.antecedent, c.antecedent] for _, c in rules
                      if possible(obeyed, a.antecedent, c.antecedent)]
        case, demanded = [a.antecedent, a.consequent], vocab.symbols_in(a.consequent)
        for second, b in rules:
            condition = _as_facts(vocab, b.antecedent) if b is not a and situations else None
            if not condition or not possible(allowed, *case, b.antecedent):
                continue  # no definite condition, or b never applies where a is obeyed
            parts = {name: value for name, value in condition.items()
                     if isinstance(value, bool) and name not in demanded
                     and possible(allowed, *case, z3.Not(vocab.assignment({name: value})[0]))}
            if not parts:
                continue  # nothing left to ask: Z3 knows already whether b applies
            both = vocab.solver([a.formula, b.formula] + facts)
            if any(possible(allowed, *situation, b.antecedent) and not possible(both, *situation, b.antecedent)
                   for situation in situations):
                pairs += [(first, second, {name: value}) for name, value in parts.items()]
    return pairs


def _thing_pairs(vocab: Vocabulary, formal: dict) -> list[tuple]:
    """Return the pairs of rules that `ask_same_thing` asks about, as (rule, rule).

    We ask about a pair that would be reported as a conflict of two rules with a
    condition each: both can apply in one situation that the assumed facts allow, they
    can't both be obeyed there, and neither condition entails the other (a rule and a
    special case of it are about the same event).
    """
    facts, rules = _not_rejected(vocab, formal)
    pairs = []
    for index, (first, a) in enumerate(rules):
        for second, b in rules[index + 1:]:
            if vocab.implies([a.antecedent], b.antecedent) or vocab.implies([b.antecedent], a.antecedent):
                continue  # one condition, or a rule and a special case of it
            if vocab.impossible([a.antecedent, b.antecedent] + facts):
                continue  # they never apply together
            if not vocab.impossible([a.antecedent, b.antecedent, a.consequent, b.consequent] + facts):
                continue  # both can be obeyed there: no conflict of the two
            pairs.append((first, second))
    return pairs


def _as_facts(vocab: Vocabulary, formula: z3.BoolRef) -> dict | None:
    """Return a formula as one value for each of its symbols, or None if it doesn't fix them all.

    (and (not door_unlocked) attempt_logged)  ->  {"door_unlocked": False, "attempt_logged": True}
    (or a b), (>= count 5), true              ->  None
    """
    names = vocab.symbols_in(formula)
    model = vocab.model([formula])
    if not names or model is None:
        return None
    values = vocab.witness(model, names)
    fixed = vocab.implies([formula], z3.And(*vocab.assignment(values)))
    return values if fixed else None
