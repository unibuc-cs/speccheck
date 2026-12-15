"""probe.py: step 6 of formalize.py. It double-checks what the LLM decided earlier, with simple questions.

The earlier steps keep what most of the answers of one model say, and those answers often
repeat one mistake. So here the model gets a smaller question: about one requirement,
about two, or about two numbers. Each is asked `samples` times (default 8), and the
answers are counted:

    "WHEN the failed attempts reach 5, lock the account"    translated as: exactly 5
    another reading:  5 or more
    question:         "6 attempts, account not locked: which reading do the words mean,
                       A, B, or either?"
    result:           with half of the answers or fewer for the translation, the rule is
                      reported as ambiguous

formalize.formalize calls these in this order. Each has its example in plan.md 5.7:

    question     one rule: its reading, a link about it, a fact that it contradicts
    parts        is one count a part of another? (first: its facts change what the others find)
    outcomes     can what two rules demand both be the case?
    conditions   can the conditions of two rules that clash both hold?
    applies      does what one rule demands make another rule apply?
    things       do two rules that clash speak of the same thing? (specs about runs only)
    words        do two rules that clash do so as they are written?

In formal.json the answers are under "probes" (a rule), "check" (a link or a fact),
"outcome_pairs", "condition_pairs", "apply_pairs", "thing_pairs", "word_pairs" and
"part_pairs". A fact that a question adds has "between" (its two rules) or, from `parts`,
"numbers", and "about" when it is of `conditions`, `applies` or `parts`.

In a spec about whole runs ("situation": "run", set by formalize(whole_run=True)) the
prompts speak of a run, not of a snapshot (_about), and `outcomes` and `conditions` also
ask about two rules that react to two different happenings.
"""

from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from typing import NamedTuple

import itertools

import z3

from .checks import analyze, is_doubtful
from .llm import LLM
from .logic import Vocabulary, describe


class Question(NamedTuple):
    """One question that `question` asks, and where its answers are stored."""

    # The instructions: QUESTION_SYSTEM (another reading), LINK_SYSTEM (a link),
    # OUTCOMES_SYSTEM (a link that only renames, see _renamed) or FACT_SYSTEM (a fact).
    system: str
    schema: dict               # the form of the answer
    prompt: str                # the requirement, the readings or the situation, as the LLM sees them
    answers: int               # how many answers to draw
    # Where the answers go: a situation of another reading, or the "check" of a link or a fact.
    record: dict
    translation_first: bool | None  # for a reading: is the translation shown as reading A? (otherwise None)


# The majority rule of the whole pipeline: a voted fact, a link, and each
# answer that the questions of this file count need more than this share of
# the answers (formalize.py uses it too).
MAJORITY = 0.5
# Answers drawn for each question, unless a function is given another count
# (`samples`). For a reading they are spread over its situations and the two orders.
ANSWERS = 8
# At most this many other readings are tried per rule.
MAX_READINGS = 3
# `outcomes` asks about at most this many pairs of rules, the first ones in the
# document (those with a rule of a change first). The six-rule specs of the
# evaluation have 2 to 5 pairs each; a part of a real project has 200. The
# report says how many pairs it left out.
MAX_PAIRS = 40
# `parts`, `conditions`, `applies`, `things` and `words` each ask at most this
# many questions for a document. Only `applies` comes near it: 200 is enough for
# every part of the real project, where 40 left out one question in three.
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

READINGS_SCHEMA = {
    "type": "object",
    "properties": {
        "readings": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "reading": {"type": "string"},
                    "antecedent": {"type": "string"},
                    "consequent": {"type": "string"},
                },
                "required": ["reading", "antecedent", "consequent"],
                "additionalProperties": False,
            },
        },
    },
    "required": ["readings"],
    "additionalProperties": False,
}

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

QUESTION_SCHEMA = {
    "type": "object",
    "properties": {
        "reason": {"type": "string"},
        "answer": {"enum": ["A", "B", "either"]},
    },
    "required": ["reason", "answer"],
    "additionalProperties": False,
}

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

LINK_SCHEMA = {
    "type": "object",
    "properties": {
        "reason": {"type": "string"},
        "answer": {"enum": ["possible", "impossible", "unclear"]},
    },
    "required": ["reason", "answer"],
    "additionalProperties": False,
}

FACT_SYSTEM = """\
You decide whether ONE requirement agrees with a statement that was assumed \
to hold in every situation of the system the requirement is about.

Read the requirement exactly as written, in its plain meaning. Answer:
- agrees: the statement can hold in every situation the requirement is about.
- contradicts: the words of the requirement show situations in which the \
statement is false.
- unclear: the words can reasonably be read both ways.

First give the reason in one or two sentences, then the answer."""

FACT_SCHEMA = {
    "type": "object",
    "properties": {
        "reason": {"type": "string"},
        "answer": {"enum": ["agrees", "contradicts", "unclear"]},
    },
    "required": ["reason", "answer"],
    "additionalProperties": False,
}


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

OUTCOMES_SCHEMA = {
    "type": "object",
    "properties": {
        "reason": {"type": "string"},
        "answer": {"enum": ["possible", "impossible", "unclear"]},
        "fact": {"type": "string"},
    },
    "required": ["reason", "answer", "fact"],
    "additionalProperties": False,
}


def question(llm: LLM, formal: dict, vocab: Vocabulary, symbol_list: str,
             temperature: float, keep_answers: bool = False, samples: int = ANSWERS) -> None:
    """Three questions about one requirement (plan.md 5.7, checks 1 to 3).

    - Is the translation the only reading of the words? The model proposes other
      readings; for one that differs, it is shown a situation in which the two differ.
      With half of the answers or fewer for the translation, the rule is reported as
      ambiguous (checks.settled).
    - Does the rule demand what a link about it claims ("removing the record means that
      it is no longer kept")? The link stays if most answers say so.
    - Does the rule agree with a voted fact that makes it impossible to obey? The fact
      is left out if most answers say that the rule contradicts it.

    Adds "probes" to the rules, and a "check" to the links and facts asked about.

    symbol_list   the symbols as shown to the model in the other steps
    keep_answers  also store every answer with its reason, and the proposed readings
                  (for the experiments)
    samples       answers drawn for each question; those about a reading are spread
                  over its situations and the two orders
    """
    descriptions = {s["name"]: s["description"] for s in formal["symbols"]}
    text_of = {rule["id"]: rule["text"] for rule in formal["rules"]}
    agreed = [rule for rule in formal["rules"] if rule["status"] == "accepted"]
    split = [rule for rule in formal["rules"]
             if rule["status"] == "ambiguous" and "alternative" in rule]
    # formal["background"] holds both kinds of assumed facts. A voted fact
    # (formalize._agreed_facts) has an id, a text and a formula. A link
    # (formalize._links) has, besides, "restates": the id of the rule it
    # restates, and the agreed restatement itself, which the question about a
    # link needs:
    #     {"id": "F1", "restates": "D2",
    #      "formula": "(=> (and deletion_confirmed property_record_removed)
    #                      (not property_record_retained_in_db))",
    #      "antecedent": "deletion_confirmed",
    #      "consequent": "(not property_record_retained_in_db)", ...}
    links = [fact for fact in formal["background"] if "restates" in fact]
    # Z3 picks only situations that the voted facts allow, so that they are
    # realistic (a record is not both removed and kept). The links are left
    # out: they are what the question about a link tests.
    voted = {fact["id"]: fact for fact in formal["background"] if "restates" not in fact}
    facts = [vocab.parse(fact["formula"]) for fact in voted.values()]

    # Other readings, from the LLM, of the rules whose translations agreed. (For
    # a rule whose translations split, the other reading is the second group.)
    def readings_of(rule: dict) -> list[dict]:
        prompt = (f"Symbols:\n{symbol_list}\n\nRequirement {rule['id']}:\n{rule['text']}\n\n"
                  f"Its reading so far: {rule['reading']}\n"
                  f"In logic: antecedent {rule['antecedent']}, consequent {rule['consequent']}")
        answers = llm.ask(READINGS_SYSTEM, prompt, READINGS_SCHEMA)
        return answers[0]["readings"][:MAX_READINGS] if answers else []

    with ThreadPoolExecutor(max_workers=16) as pool:
        proposals = list(pool.map(readings_of, agreed))

    # With Z3: drop the readings that mean the same as the translation, and
    # pick the situations to ask about.
    for rule, proposed in zip(agreed, proposals):
        rule["probes"] = _other_readings(vocab, rule, proposed, facts, same_symbols=True)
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
        # A link that only renames (see _renamed) is also asked about with
        # both symbols in view: can the one hold and the other not?
        apart = _renamed(vocab, rule_of[link["restates"]], link)
        if apart:
            own, other = apart
            link.setdefault("check", {})["renames"] = {"own": own, "other": other}
            prompt = (f"Statement A:\n{describe(own, descriptions)}\n\n"
                      f"Statement B:\n{describe(other, descriptions)}")
            questions.append(Question(_about(OUTCOMES_SYSTEM, formal), OUTCOMES_SCHEMA, prompt, samples,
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

    with ThreadPoolExecutor(max_workers=16) as pool:
        replies = list(pool.map(ask, questions))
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
                confirmed = not total or counts["impossible"] > MAJORITY * total
            # A link that only renames: the two symbols must be one thing, so
            # most answers must say that the one cannot hold without the other.
            if "renames" in link["check"]:
                counts = _count(link["check"]["renames"], OUTCOMES_SCHEMA, keep_answers)
                total = sum(counts.values())
                confirmed = confirmed and (not total or counts["impossible"] > MAJORITY * total)
            link["check"]["verdict"] = "confirmed" if confirmed else "rejected"
    # A voted fact already has a majority behind it, so it is left out only when
    # most answers say the requirement contradicts it.
    for fact_id in suspects:
        counts = _count(voted[fact_id]["check"], FACT_SCHEMA, keep_answers)
        rejected = counts["contradicts"] > MAJORITY * sum(counts.values())
        voted[fact_id]["check"]["verdict"] = "rejected" if rejected else "confirmed"


def _other_readings(vocab: Vocabulary, rule: dict, proposed: list[dict], facts: list,
                    same_symbols: bool) -> list[dict]:
    """The proposed readings that differ from the translation, each with its situations.

    For each reading kept, up to two situations: one in which the translation is obeyed
    and the reading broken, and the other way round if there is one.

    same_symbols  keep only readings over the translation's own symbols. A reading that
                  the model proposes with other symbols usually borrows a condition from
                  another requirement ("only if the order is not canceled"), and the
                  answers would then be about that requirement.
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


def _pair_prompt(rule: dict, probe: dict, situation: dict, translation_first: bool,
                 descriptions: dict) -> str:
    """The question about another reading in one situation (requirement, readings A and B, facts)."""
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
    """A situation in which the rule applies and the link's claim is false, or None.

    For the link of D2 in the comment of `question`: deletion_confirmed = TRUE,
    property_record_retained_in_db = TRUE. Only the symbols of the restatement are used,
    not D2's own property_record_removed: its description ("removed from the active data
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
    """Is the link the rule's own demand, moved to another symbol? Then: a case of the two apart.

        rule    "... `shipping.max_parcels` is the integer 20"   (= shipping_max_parcels 20)
        link    the same demand, for the limit of a batch        (= shipping_max_batch_parcels 20)

    The question about a link does not show the rule's own symbol, so the model takes
    the one it sees for the one in the requirement, and confirms such a link. A second
    question shows both: "A: shipping_max_parcels = 20. B: shipping_max_batch_parcels =
    21." If the two are one thing, A and B cannot both hold. Returns A and B, or None
    when the link is not of this shape.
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
    # A value of the other symbol that breaks the restatement; for a number,
    # the one next to the value of the rule's own symbol (20 and 21).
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
    """Count the answers to one question about a link or a fact, by answer, and store them."""
    replies = [reply for _, answers in check.pop("replies", []) for reply in answers]
    counts = {choice: 0 for choice in schema["properties"]["answer"]["enum"]}
    for reply in replies:
        counts[reply["answer"]] += 1
    check["answers"] = counts
    if keep_answers:
        check["replies"] = replies
    return counts


def _contradicting_facts(vocab: Vocabulary, rule, facts: dict) -> list[str]:
    """The smallest set of voted facts that makes `rule` impossible to obey.

    facts  fact id -> formula (the voted facts)

    Returns [] when the rule can be obeyed somewhere it applies (or never
    applies). Otherwise the ids of a set of facts that rules that out, from
    which no fact can be dropped.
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


# ------------------------------------------- two rules: outcomes, conditions, applies


# The prompt of `conditions`. It says more than OUTCOMES_SYSTEM, that of `outcomes`,
# about what "impossible" may rest on: what a well-behaved system would merely
# prevent ("an out-of-service machine cannot accept a container") is not impossible.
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


def _about(prompt: str, formal: dict) -> str:
    """The prompt of a question about two statements, for the kind of situation the spec is about.

    A moment (the default), or a whole run of the system, in which things
    happen one after the other ("situation": "run" in the formal model).
    """
    if formal.get("situation") != "run":
        return prompt
    return (prompt
            .replace("ONE snapshot of a software system", "ONE run of a software system")
            .replace("ONE snapshot of that system", "ONE run of that system")
            .replace("in the same snapshot?",
                     "in the same run? A run goes from a request to its end, and what the "
                     "statements say may happen at different times in it."))


def _first(pairs: list[tuple], first: set | None) -> list[tuple]:
    """The pairs with one of the rules in `first` in front, in their order (see outcomes)."""
    if not first:
        return pairs
    return sorted(pairs, key=lambda pair: not (pair[0]["id"] in first or pair[1]["id"] in first))


def outcomes(llm: LLM, formal: dict, vocab: Vocabulary, temperature: float,
             keep_answers: bool = False, first: set | None = None, samples: int = ANSWERS) -> None:
    """For two rules that can apply together: can what they demand both be the case?

    "Take the price from the balance" became payment_taken, "refuse all payments"
    payment_refused, and to Z3 both can be true. The model gets the two outcomes as
    facts with their descriptions, not the requirements (plan.md 5.7, check 4). Where
    most answers say "impossible", formal["background"] gets a fact with "between",
    which can only add a conflict: (not (and payment_taken payment_refused)).
    formal["outcome_pairs"] gets every pair asked about, with the count of its answers.

    first         the rules whose pairs are asked about first: at most MAX_PAIRS are
                  asked about, and the rules of a change are the last of the document
    keep_answers  also store every answer with its reason (for the experiments)
    samples       answers drawn for each pair
    """
    descriptions = {s["name"]: s["description"] for s in formal["symbols"]}
    pairs = _first(list(_open_pairs(vocab, formal)), first)
    if len(pairs) > MAX_PAIRS:
        formal["outcome_pairs_skipped"] = len(pairs) - MAX_PAIRS
        pairs = pairs[:MAX_PAIRS]
    system = _about(OUTCOMES_SYSTEM, formal)

    def ask(pair: tuple) -> list[dict]:
        _, _, first_demands, second_demands = pair
        prompt = (f"Statement A:\n{describe(first_demands, descriptions)}\n\n"
                  f"Statement B:\n{describe(second_demands, descriptions)}")
        return llm.ask(system, prompt, OUTCOMES_SCHEMA, samples, temperature)

    with ThreadPoolExecutor(max_workers=16) as pool:  # LLM calls only
        replies = list(pool.map(ask, pairs))

    formal["outcome_pairs"] = []
    for (first, second, _, _), answers in zip(pairs, replies):
        counts = Counter({choice: 0 for choice in OUTCOMES_SCHEMA["properties"]["answer"]["enum"]})
        counts.update(reply["answer"] for reply in answers)
        record = {"rules": [first["id"], second["id"]], "answers": dict(counts)}
        if keep_answers:
            record["replies"] = answers
        formal["outcome_pairs"].append(record)
        if counts["impossible"] > MAJORITY * len(answers):
            sentence = next((reply["fact"].strip() for reply in answers
                             if reply["answer"] == "impossible" and reply["fact"].strip()), "")
            formal["background"].append({
                "id": f"F{len(formal['background']) + 1}",
                "text": (f"What {first['id']} and {second['id']} demand cannot both be the case"
                         + (f": {sentence}" if sentence else ".")),
                "formula": f"(not (and {first['consequent']} {second['consequent']}))",
                "support": f"{counts['impossible']}/{len(answers)}",
                "between": [first["id"], second["id"]],
            })


def conditions(llm: LLM, formal: dict, vocab: Vocabulary, temperature: float,
               keep_answers: bool = False, first: set | None = None, samples: int = ANSWERS) -> None:
    """For two rules that clash: can their conditions both hold?

    "WHEN tasks.md does not exist THEN proceed without a warning" and "WHEN the agent
    reads tasks.md AND incomplete tasks are found THEN display a warning" clash only
    where a file is read and does not exist. The model gets the two conditions as facts,
    without what they say alike, and not the requirements (plan.md 5.7, check 5). Where
    most answers say "impossible", formal["background"] gets a fact with "about":
    "conditions": (not (and <condition of R5> <condition of R7>)). With it a conflict
    proven from the rules alone is marked doubtful, and one that needs an assumed fact
    is not found any more (checks.find_conflicts). formal["condition_pairs"] gets every
    pair asked about, with the count of its answers.

    first, keep_answers, samples: as in `outcomes`. At most MAX_QUESTIONS pairs.
    """
    descriptions = {s["name"]: s["description"] for s in formal["symbols"]}
    pairs = _first(list(_clashing_pairs(vocab, formal)), first)
    if len(pairs) > MAX_QUESTIONS:
        formal["condition_pairs_skipped"] = len(pairs) - MAX_QUESTIONS
        pairs = pairs[:MAX_QUESTIONS]
    system = _about(CONDITIONS_SYSTEM, formal)

    def ask(pair: tuple) -> list[dict]:
        _, _, first_only, second_only = pair
        prompt = (f"Statement A:\n{describe(first_only, descriptions)}\n\n"
                  f"Statement B:\n{describe(second_only, descriptions)}")
        return llm.ask(system, prompt, OUTCOMES_SCHEMA, samples, temperature)

    with ThreadPoolExecutor(max_workers=16) as pool:  # LLM calls only
        replies = list(pool.map(ask, pairs))

    formal["condition_pairs"] = []
    for (first, second, _, _), answers in zip(pairs, replies):
        counts = Counter({choice: 0 for choice in OUTCOMES_SCHEMA["properties"]["answer"]["enum"]})
        counts.update(reply["answer"] for reply in answers)
        record = {"rules": [first["id"], second["id"]], "answers": dict(counts)}
        if keep_answers:
            record["replies"] = answers
        formal["condition_pairs"].append(record)
        if counts["impossible"] > MAJORITY * len(answers):
            sentence = next((reply["fact"].strip() for reply in answers
                             if reply["answer"] == "impossible" and reply["fact"].strip()), "")
            formal["background"].append({
                "id": f"F{len(formal['background']) + 1}",
                "text": (f"The conditions of {first['id']} and {second['id']} cannot both hold"
                         + (f": {sentence}" if sentence else ".")),
                "formula": f"(not (and {first['antecedent']} {second['antecedent']}))",
                "support": f"{counts['impossible']}/{len(answers)}",
                "between": [first["id"], second["id"]],
                "about": "conditions",
            })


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

APPLIES_SCHEMA = {
    "type": "object",
    "properties": {
        "reason": {"type": "string"},
        "answer": {"enum": ["yes", "no", "unclear"]},
        "fact": {"type": "string"},
        "by": {"enum": ["condition", "demand", "none"]},
    },
    "required": ["reason", "answer", "fact", "by"],
    "additionalProperties": False,
}


def applies(llm: LLM, formal: dict, vocab: Vocabulary, temperature: float,
            keep_answers: bool = False, first: set | None = None, samples: int = ANSWERS) -> None:
    """For two rules a and b: does what a demands make b apply?

    A contradiction can be a chain. In a late-arrival run with a plan in which a guest
    is checked in:
        R1  "WHEN a call of check_in_guest succeeds in a run with a plan THEN an earlier
             call of ask_manager in the run was approved"
        R4  "WHEN a call of ask_manager is made THEN the run is not a late-arrival run"
    The two do not clash by themselves: nothing says that an approved call was made. So
    the model gets the words of a and one part of the condition of b, as a statement B,
    and says whether B must be true wherever a applies and is obeyed (plan.md 5.7, check
    6). Where most answers say "yes", formal["background"] gets a fact with "about":
    "applies": (=> (and <condition of R1> <demand of R1>) ask_manager_called).
    formal["apply_pairs"] gets every question, with the count of its answers and what
    they say makes B true ("by"). Asked only where an answer can add a finding
    (_bridge_pairs), at most MAX_QUESTIONS times.

    first  the rules of a change: only the pairs with one of them are asked about, so
           that a conflict among the older rules is not shown as the change's
    keep_answers, samples: as in `outcomes`
    """
    descriptions = {s["name"]: s["description"] for s in formal["symbols"]}
    pairs = [pair for pair in _bridge_pairs(vocab, formal)
             if not first or pair[0]["id"] in first or pair[1]["id"] in first]
    if len(pairs) > MAX_QUESTIONS:
        formal["apply_pairs_skipped"] = len(pairs) - MAX_QUESTIONS
        pairs = pairs[:MAX_QUESTIONS]
    system = _about(APPLIES_SYSTEM, formal)

    def ask(pair: tuple) -> list[dict]:
        a, _, part = pair
        prompt = f"Requirement:\n{a['text']}\n\nStatement B:\n{describe(part, descriptions)}"
        return llm.ask(system, prompt, APPLIES_SCHEMA, samples, temperature)

    with ThreadPoolExecutor(max_workers=16) as pool:  # LLM calls only
        replies = list(pool.map(ask, pairs))

    formal["apply_pairs"] = []
    for (a, b, part), answers in zip(pairs, replies):
        counts = Counter({choice: 0 for choice in APPLIES_SCHEMA["properties"]["answer"]["enum"]})
        counts.update(reply["answer"] for reply in answers)
        record = {"rules": [a["id"], b["id"]], "part": part, "answers": dict(counts)}
        if keep_answers:
            record["replies"] = answers
        formal["apply_pairs"].append(record)
        if counts["yes"] > MAJORITY * len(answers):
            (name, value), = part.items()
            sentence = next((reply["fact"].strip() for reply in answers
                             if reply["answer"] == "yes" and reply["fact"].strip()), "")
            # Does the condition of a alone give B, whatever a demands? Then the
            # fact says so. With "(and condition demand) => B" in its place, a
            # situation that b forbids by itself would look like a clash of a
            # and b: the solver needs the demand of a to get B (checks._search).
            by = Counter(reply.get("by") for reply in answers if reply["answer"] == "yes")
            given = by["condition"] > by["demand"]
            record["by"] = {"condition": by["condition"], "demand": by["demand"]}
            when = a["antecedent"] if given else f"(and {a['antecedent']} {a['consequent']})"
            formal["background"].append({
                "id": f"F{len(formal['background']) + 1}",
                "text": (f"Where {a['id']} applies{'' if given else ' and is obeyed'}, "
                         f"a part of the condition of {b['id']} holds" + (f": {sentence}" if sentence else ".")),
                "formula": f"(=> {when} {name if value else f'(not {name})'})",
                "support": f"{counts['yes']}/{len(answers)}",
                "between": [a["id"], b["id"]],
                "about": "applies",
            })


# ------------------------------------------------------------------- things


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

THINGS_SCHEMA = {
    "type": "object",
    "properties": {
        "a_about": {"type": "string"},
        "b_about": {"type": "string"},
        "answer": {"enum": ["same", "different", "unclear"]},
    },
    "required": ["a_about", "b_about", "answer"],
    "additionalProperties": False,
}


def things(llm: LLM, formal: dict, vocab: Vocabulary, temperature: float,
           keep_answers: bool = False, first: set | None = None, samples: int = ANSWERS) -> None:
    """In a spec about runs: do two rules that clash speak of the same thing?

    Many calls are made in one run, and "the agent making it" became one fact about the
    run:
        "WHEN a call of ask_ramp_chief is made THEN the agent making it is the ramp agent"
        "WHEN a call of open_night_shift is made THEN the agent making it is the night agent"
    The two clash in every run that has both calls. The model gets the words of the two
    rules, names what each demand is about, and says whether it is the same thing
    (plan.md 5.7, check 7). No fact comes of it: formal["thing_pairs"] gets every pair
    asked about, with the count of its answers and what each demand is about, and
    checks._mark_different_things marks a conflict of exactly the two as doubtful when
    more than half of the answers say "different".

    Asked only where "situation" is "run", of the pairs of _separate_pairs.
    keep_answers, samples, first: as in `applies`. At most MAX_QUESTIONS questions.
    """
    if formal.get("situation") != "run":
        return
    pairs = [pair for pair in _separate_pairs(vocab, formal)
             if not first or pair[0]["id"] in first or pair[1]["id"] in first]
    if len(pairs) > MAX_QUESTIONS:
        formal["thing_pairs_skipped"] = len(pairs) - MAX_QUESTIONS
        pairs = pairs[:MAX_QUESTIONS]

    def ask(pair: tuple) -> list[dict]:
        a, b = pair
        prompt = f"Requirement A:\n{a['text']}\n\nRequirement B:\n{b['text']}"
        return llm.ask(THINGS_SYSTEM, prompt, THINGS_SCHEMA, samples, temperature)

    with ThreadPoolExecutor(max_workers=16) as pool:  # LLM calls only
        replies = list(pool.map(ask, pairs))

    formal["thing_pairs"] = []
    for (a, b), answers in zip(pairs, replies):
        counts = Counter({choice: 0 for choice in THINGS_SCHEMA["properties"]["answer"]["enum"]})
        counts.update(reply["answer"] for reply in answers)
        larger = max(counts, key=counts.get)
        said = next((reply for reply in answers if reply["answer"] == larger), {})
        record = {"rules": [a["id"], b["id"]], "answers": dict(counts),
                  "about": [said.get("a_about", "").strip(), said.get("b_about", "").strip()]}
        if keep_answers:
            record["replies"] = answers
        formal["thing_pairs"].append(record)


# -------------------------------------------------------------------- parts
# (asked before outcomes, conditions, applies, things and words: its facts can
# change what they find)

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

PARTS_SCHEMA = {
    "type": "object",
    "properties": {
        "a_counts": {"type": "string"},
        "b_counts": {"type": "string"},
        "answer": {"enum": ["a_in_b", "b_in_a", "apart", "other"]},
    },
    "required": ["a_counts", "b_counts", "answer"],
    "additionalProperties": False,
}


def parts(llm: LLM, formal: dict, vocab: Vocabulary, temperature: float,
          keep_answers: bool = False, first: set | None = None, samples: int = ANSWERS) -> None:
    """Is one count a part of another?

    "The steps of a run are at most 40" and "water_tray succeeds n times, and the work
    is handed over n times, for any n from 1 to 30" do not fit, and to Z3 the steps, the
    calls and the hand-overs are three numbers with nothing between them. For every two
    whole numbers that the rules use, the model gets their names and descriptions, and
    no requirement; it writes what each one counts, and says how the two are related
    (plan.md 5.7, check 9). Where more than half of the answers call one a part of the
    other, formal["background"] gets a fact with "about": "parts":
        (and (>= run_steps (+ water_tray_successes soil_checker_handovers))
             (>= water_tray_successes 0) (>= soil_checker_handovers 0))
    Two parts are added up only if most answers call the two "apart"; a part that
    overlaps another gives a fact of its own, (>= total part). formal["part_pairs"] gets
    every pair asked about, with the count of its answers and what each number counts.

    A rejected rule takes no part. keep_answers, samples, first: as in `outcomes`; a
    pair counts as a rule's when the rule uses one of its two numbers. At most
    MAX_QUESTIONS questions.
    """
    descriptions = {s["name"]: s["description"] for s in formal["symbols"]}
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
    if len(pairs) > MAX_QUESTIONS:
        formal["part_pairs_skipped"] = len(pairs) - MAX_QUESTIONS
        pairs = pairs[:MAX_QUESTIONS]
    system = _about(PARTS_SYSTEM, formal)

    def ask(pair: tuple) -> list[dict]:
        a, b = pair
        prompt = f"Number A: {a}\n{descriptions[a]}\n\nNumber B: {b}\n{descriptions[b]}"
        return llm.ask(system, prompt, PARTS_SCHEMA, samples, temperature)

    with ThreadPoolExecutor(max_workers=16) as pool:  # LLM calls only
        replies = list(pool.map(ask, pairs))

    formal["part_pairs"] = []
    for (a, b), answers in zip(pairs, replies):
        counts = Counter({choice: 0 for choice in PARTS_SCHEMA["properties"]["answer"]["enum"]})
        counts.update(reply["answer"] for reply in answers)
        larger = max(counts, key=counts.get)
        said = next((reply for reply in answers if reply["answer"] == larger), {})
        record = {"numbers": [a, b], "answers": dict(counts),
                  "counts": [said.get("a_counts", "").strip(), said.get("b_counts", "").strip()]}
        if keep_answers:
            record["replies"] = answers
        formal["part_pairs"].append(record)

    inside: dict[str, list] = {}  # a total -> its parts, with the votes for each
    apart = set()                 # two numbers of which nothing is counted by both
    for record in formal["part_pairs"]:
        (a, b), counts, asked = record["numbers"], record["answers"], sum(record["answers"].values())
        if counts["a_in_b"] > MAJORITY * asked:
            inside.setdefault(b, []).append((a, f"{counts['a_in_b']}/{asked}"))
        elif counts["b_in_a"] > MAJORITY * asked:
            inside.setdefault(a, []).append((b, f"{counts['b_in_a']}/{asked}"))
        elif counts["apart"] > MAJORITY * asked:
            apart.add(frozenset((a, b)))
    for total, its_parts in inside.items():
        together = []  # parts of which no two overlap: the total is at least their sum
        for part in its_parts:
            if all(frozenset((part[0], other)) in apart for other, _ in together):
                together.append(part)
        for group in [together] + [[part] for part in its_parts if part not in together]:
            numbers = [name for name, _ in group]
            least = f"(+ {' '.join(numbers)})" if len(numbers) > 1 else numbers[0]
            formula = f"(and (>= {total} {least}) " + " ".join(f"(>= {name} 0)" for name in numbers) + ")"
            formal["background"].append({
                "id": f"F{len(formal['background']) + 1}",
                "text": (f"A total and its parts: {total} is at least {' plus '.join(numbers)}. "
                         f"{total}: {descriptions[total]} "
                         + " ".join(f"{name}: {descriptions[name]}" for name in numbers)),
                "formula": formula,
                "support": min(votes for _, votes in group),
                "about": "parts",
                "numbers": [total] + numbers,
            })


# -------------------------------------------------------------------- words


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

WORDS_SCHEMA = {
    "type": "object",
    "properties": {
        "a_says": {"type": "string"},
        "b_says": {"type": "string"},
        "together": {"type": "string"},
        "answer": {"enum": ["clash", "apart", "unclear"]},
    },
    "required": ["a_says", "b_says", "together", "answer"],
    "additionalProperties": False,
}


def words(llm: LLM, formal: dict, temperature: float, keep_answers: bool = False,
          first: set | None = None, samples: int = ANSWERS) -> None:
    """Does a conflict of two rules hold in the words of the two?

    A formula can say more than the words of its rule: "it never succeeds for a vehicle
    that is flagged" written as "it never succeeds", or an example "... while the ramp
    is closed" written with the condition of the example before it. For each conflict of
    two rules that the checks find and do not doubt (checks.analyze, on the formal model
    as it is now), the model gets the words of the two rules and the situation of the
    conflict. It writes what each rule says and what has to happen for both to be
    obeyed, and then answers whether the two clash as they are written (plan.md 5.7,
    check 8). No fact comes of it: formal["word_pairs"] gets every conflict asked about,
    with the count of its answers, and checks._mark_apart marks a conflict of exactly
    the two rules as doubtful when more than half of the answers say "apart".

    keep_answers, samples, first: as in `applies`. At most MAX_QUESTIONS questions.
    """
    by_id = {rule["id"]: rule for rule in formal["rules"]}
    descriptions = {s["name"]: s["description"] for s in formal["symbols"]}
    # words=False: asked again, the answers of an earlier asking do not decide what is asked.
    found = [finding for finding in analyze(formal, readings=False, words=False)
             if finding["type"] == "conflict" and len(finding["rules"]) == 2 and not is_doubtful(finding)
             and (not first or first & set(finding["rules"]))]
    if len(found) > MAX_QUESTIONS:
        formal["word_pairs_skipped"] = len(found) - MAX_QUESTIONS
        found = found[:MAX_QUESTIONS]

    def ask(finding: dict) -> list[dict]:
        a, b = (by_id[name] for name in finding["rules"])
        prompt = (f"Requirement A:\n{a['text']}\n\nRequirement B:\n{b['text']}\n\n"
                  "The situation in which the program says they cannot both be obeyed:\n"
                  f"{describe(finding['when'], descriptions)}")
        return llm.ask(WORDS_SYSTEM, prompt, WORDS_SCHEMA, samples, temperature)

    with ThreadPoolExecutor(max_workers=16) as pool:  # LLM calls only
        replies = list(pool.map(ask, found))

    formal["word_pairs"] = []
    for finding, answers in zip(found, replies):
        counts = Counter({choice: 0 for choice in WORDS_SCHEMA["properties"]["answer"]["enum"]})
        counts.update(reply["answer"] for reply in answers)
        larger = max(counts, key=counts.get)
        said = next((reply for reply in answers if reply["answer"] == larger), {})
        record = {"rules": list(finding["rules"]), "answers": dict(counts),
                  "said": " ".join(said.get("together", "").split())}
        if keep_answers:
            record["replies"] = answers
        formal["word_pairs"].append(record)


def _separate_pairs(vocab: Vocabulary, formal: dict) -> list[tuple]:
    """For `things`: the pairs of rules to ask about, as (rule, rule).

    A pair that would be reported as a conflict of two rules with a condition each: both
    can apply in one situation that the assumed facts allow, they cannot both be obeyed
    there, and neither condition entails the other (a rule and a special case of it are
    about the same happening). As in checks.py, a rejected rule takes no part and an
    ambiguous one is taken with its first reading; so in the three functions below.
    """
    facts = [vocab.parse(fact["formula"]) for fact in formal["background"]
             if fact.get("check", {}).get("verdict") != "rejected"]
    rules = [(data, vocab.rule(data)) for data in formal["rules"] if data.get("status") != "rejected"]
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


def _bridge_pairs(vocab: Vocabulary, formal: dict) -> list[tuple]:
    """For `applies`: the questions to ask, as (rule a, rule b, one part of the condition of b).

    Asked only where the answer can add a finding or lift a doubt:
    - the condition of b is one definite state of its symbols (_as_facts);
    - in some situation in which a applies, alone or with one more rule c, the rules
      can all be obeyed, the condition of b can hold as well, and then a and b, these
      two alone, clash;
    - the part is a yes/no fact that a neither gives nor excludes: it is no symbol of
      what a demands, and Z3 with the facts cannot tell. One question for each part.
    """
    facts = [vocab.parse(fact["formula"]) for fact in formal["background"]
             if fact.get("check", {}).get("verdict") != "rejected"]
    rules = [(data, vocab.rule(data)) for data in formal["rules"] if data.get("status") != "rejected"]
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


def _clashing_pairs(vocab: Vocabulary, formal: dict) -> list[tuple]:
    """For `conditions`: the pairs of rules to ask about, as (rule, rule, what only the
    condition of one says, what only the condition of the other says).

    A pair that would be reported as a conflict that is not doubtful: both rules can
    apply in one situation that the assumed facts allow, and cannot both be obeyed
    there; they do not react to two different events (that conflict is doubtful anyway,
    checks._search), unless the spec is about whole runs; each condition is one definite
    state of its symbols (_as_facts) and says something that the other does not.
    """
    facts = [vocab.parse(fact["formula"]) for fact in formal["background"]
             if fact.get("check", {}).get("verdict") != "rejected"]
    usable = []  # (rule dict, compiled rule, the events it reacts to, its condition as facts)
    for data in formal["rules"]:
        if data.get("status") != "rejected":
            rule = vocab.rule(data)
            condition = _as_facts(vocab, rule.antecedent)
            if condition:
                usable.append((data, rule, vocab.events_of(data), condition))
    pairs = []
    whole_run = formal.get("situation") == "run"
    for index, (first, a, a_events, a_condition) in enumerate(usable):
        for second, b, b_events, b_condition in usable[index + 1:]:
            if not whole_run and a_events and b_events and not a_events & b_events:
                continue  # two different events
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


def _open_pairs(vocab: Vocabulary, formal: dict) -> list[tuple]:
    """For `outcomes`: the pairs of rules to ask about, as (rule, rule, what one demands,
    what the other demands).

    A pair between which a missing fact could hide a conflict: both rules can apply in
    one situation that the assumed facts allow; they do not react to two different
    events (that conflict would be doubtful anyway, checks._search), unless the spec is
    about whole runs; what they demand shares no symbol, and no fact already says that
    the two exclude each other; and what each demands is one definite state of its
    symbols (_as_facts).
    """
    facts = [vocab.parse(fact["formula"]) for fact in formal["background"]
             if fact.get("check", {}).get("verdict") != "rejected"]
    usable = []  # (rule dict, compiled rule, the events it reacts to, what it demands as facts)
    for data in formal["rules"]:
        if data.get("status") != "rejected":
            rule = vocab.rule(data)
            demands = _as_facts(vocab, rule.consequent)
            if demands:
                usable.append((data, rule, vocab.events_of(data), demands))
    pairs = []
    whole_run = formal.get("situation") == "run"
    for index, (first, a, a_events, a_demands) in enumerate(usable):
        for second, b, b_events, b_demands in usable[index + 1:]:
            if not whole_run and a_events and b_events and not a_events & b_events:
                continue  # two different events
            if a_demands.keys() & b_demands.keys():
                continue  # a symbol in common: Z3 sees how the two relate
            if vocab.impossible([a.antecedent, b.antecedent] + facts):
                continue  # they never apply together
            if vocab.impossible([a.consequent, b.consequent] + facts):
                continue  # the facts already say that the two exclude each other
            pairs.append((first, second, a_demands, b_demands))
    return pairs


def _as_facts(vocab: Vocabulary, formula: z3.BoolRef) -> dict | None:
    """A formula as one value for each of its symbols, or None if it does not fix them all.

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
