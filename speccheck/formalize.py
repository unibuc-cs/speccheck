"""formalize.py: stage 1, from spec text to formal.json. LLM + Z3.

Six steps. Z3 only answers questions about formulas ("can any situation
tell these two apart?"); the grouping, voting and counting below is done by
this file:

    1. read     one LLM call lists the atomic rules of the document, with the
                event each one reacts to (its trigger), and the symbols
                (variables) needed to express them (_read).
    2. sample   each rule is translated to logic N times, independently
                (_translate). N is `samples`, 8 by default (speccheck
                --samples), and the same N holds in the steps below.
    3. cluster  the N translations are put in groups that mean the same: two
                go together when Z3 proves that no situation tells them apart.
                If they (nearly) all mean the same, the rule is accepted. If
                they split into two camps, the rule is ambiguous, and the
                second camp is the other reading that probe.question asks
                about. If
                they scatter, the rule is rejected as too unclear. Where
                the translations differ only in which symbols they use, they
                vote first, and the rule is accepted with what more than
                half of them entail (_try_symbol_vote). A rule is also
                rejected, and marked "empty", if the chosen translation
                demands nothing (_judge).
                A rule that is not accepted, and of which a translation
                demands nothing, lacks a symbol for what it demands. Such
                rules are read once more, alone, for the symbols they lack,
                and translated again with the longer list (_read_again).
                So is a rule whose chosen translation can never be obeyed
                where the rule applies ("... => false"): it takes the new
                translation if that one is accepted and can be obeyed, and
                stays as it was otherwise.
    4. facts    the LLM is asked N times which domain facts connect the
                symbols ("a door cannot be open and closed"). A fact is kept
                when Z3 proves that it follows from more than half of the N
                answers (_agreed_facts).
    5. links    a rule whose outcome has a symbol that no other rule uses
                ("remove the record") is translated N more times, with only
                the outcomes of the other rules ("the record is retained").
                If most answers agree ("not retained"), that meaning becomes
                an assumed fact, a "link" (example: _links).
    6. probe    simple questions about concrete situations, each answered
                N times; what most answers say counts. In the order asked:
                probe.question    about one requirement: is the translation
                                  the only reading of its words? does the
                                  rule demand what its link claims? does it
                                  agree with the facts that make it
                                  impossible to obey?
                probe.parts       about two whole numbers: is one count a
                                  part of the other? If so, an assumed fact.
                probe.outcomes    about two rules that can apply together:
                                  can what they demand both be the case? If
                                  not, an assumed fact.
                probe.conditions  about two rules that clash: can their
                                  conditions both hold? If not, an assumed
                                  fact, and the clash is doubtful.
                probe.applies     does what one rule demands make another
                                  rule apply? If so, an assumed fact.
                probe.things      in a spec about runs, about two rules that
                                  clash and have each a condition of its
                                  own: is what they demand about the same
                                  thing? If not, the clash is doubtful.
                probe.words       about a conflict of two rules that the
                                  checks find: do the two clash as they are
                                  written? If not, the conflict is doubtful.

The prompts below are generic: nothing in this file is about any one spec.
"""

import math
import re
from concurrent.futures import ThreadPoolExecutor

import z3

from .llm import LLM
from .logic import Rule, Vocabulary
from .probe import MAJORITY, applies, conditions, outcomes, parts, question, things, words

# Entropy thresholds for the cluster step (natural logarithm).
# With 8 samples:  8/0 -> 0.00, 7/1 -> 0.38   accepted
#                  6/2 -> 0.56, 5/3 -> 0.66   ambiguous
#                  4/2/2 -> 1.04              rejected
LOW_ENTROPY = 0.4
HIGH_ENTROPY = 1.0

# _read has the model copy every requirement word for word and list every
# symbol, so its answer grows with the document. For the 100-requirement spec in
# experiments/sets/size2 it is 16,799 tokens, about 170 per requirement.
# An answer that is cut off is not valid JSON, and the whole run fails.
# The server sets the upper bound: the prompt and the answer together must fit
# in its context window (--max-model-len 32768 in experiments/slurm/serve.sbatch),
# and vLLM refuses a request that asks for more. 24576 leaves 8192 tokens for
# the prompt (the instructions and the document), and is enough for about 140
# requirements. On a server with a smaller window, lower it.
READ_MAX_TOKENS = 24576

# The longest answer allowed for one translation of one rule (_translate, for
# steps 2 and 5).
# Such an answer is one sentence and two formulas: the longest of the 99,452
# saved in experiments/results/ has 652 characters, about 200 tokens. The
# default of llm.ask, 4096, reserves room that is never used.
TRANSLATE_MAX_TOKENS = 1024

# ---------------------------------------------------------------- step 1: read

READ_SYSTEM = """\
You prepare a software requirements document for formal analysis.

1. rules: list every atomic requirement: each statement of what the system \
shall or shall not do, and under which condition. One acceptance criterion or \
one scenario is one rule. Copy its text word for word (join a multi-line \
scenario into one sentence). Use the document's own label as id (such as "R1" \
or "2.3"); if there are no labels, number them R1, R2, ... Leave out titles, \
user stories and explanations. trigger: the name of the event symbol (see \
below) for the happening the rule reacts to, such as connection_failed for \
"WHEN a connection attempt fails for the third time"; empty when the rule \
reacts to a state ("WHILE ...") or always applies.

2. symbols: the variables needed to write ALL the rules in logic. Together \
they describe one snapshot of the system: what is the case or is happening \
(events, inputs, states), and what the system does in response.
- sort "Bool" for a yes/no fact, "Int" or "Real" for a quantity, "Enum" for \
exactly one of several named values (list at least two in "values"; otherwise \
leave "values" empty). A single state that either holds or not is a Bool. \
All names, including enum values, must be distinct.
- names are lowercase snake_case.
- A symbol stands for one observable fact about the system or its \
environment (a lamp is lit, a file exists, access is granted), not for a \
sentence of the document. Break a phrase down into the facts it is about.
- A symbol never holds a condition or a restriction: words like "only", \
"if", "unless", "all" belong in the logic, not in a symbol name (not \
lamp_lit_only_at_night, but lamp_lit and is_night).
- Rules that concern the same fact must share its symbol, even when they use \
different words, so that a clash between them can be seen: "switch the lamp \
off" and "the lamp stays lit" are both about lamp_lit. Opposites share one \
symbol too: "unavailable" is "not available".
- Something that happens at one moment (a request is made, a button is \
pressed, a train arrives, an attempt fails) gets its own Bool symbol with \
event: true, separate from the properties of what was sent. Also when the \
document counts it: "the fifth wrong password" is the event \
wrong_password_entered, and "a connection attempt fails for the third time" \
is the event connection_failed, each plus a quantity for the count. Every \
other symbol (a state, a quantity, something the system does) has event: false.
- If a phrase could reasonably mean more than one observable fact (for \
example "disable" may mean switched off, or merely hidden), declare a symbol \
for each of those facts so the difference can be expressed.
- description: one phrase that pins the meaning down."""

# Added to READ_SYSTEM when rules are read with symbols that exist already:
# the second read of the rules that lack a symbol (_read_again, which adds
# READ_AGAIN after it). The user message then starts with those symbols.
#
# Its second paragraph is there because the list invites the model to tie a
# rule to an event of the list that the rule does not name. For "WHEN a
# person is younger than 17 THEN ..." it gave the listed event "a person
# registers" as trigger, and described its new symbol as "the age of the
# person attempting to register". The translations, which are shown the
# descriptions, then disagreed on whether the event belongs to the condition,
# and the rule was rejected.
READ_MORE = """

The document is an ADDITION to a system that is described already. The \
symbols of that system are listed before the document. Use a listed symbol \
wherever it fits the meaning: a new rule about a fact that already has a \
symbol MUST use that symbol, also when the rule says it in other words, so \
that a clash with the rules written before can be seen. Add a symbol only \
for a fact that no listed symbol stands for. Under "symbols", give only the \
symbols you add (an empty list if the listed ones are enough).

Read each rule by its own words. The trigger of a rule may be a listed \
event, but only when the words of the rule name that happening; a rule whose \
words name no happening has an empty trigger, also when a listed event seems \
related. Describe a symbol you add by the fact alone, not by a listed event \
("the brightness of the lamp", not "the brightness of the lamp that was \
switched on")."""

# Added after READ_MORE for the second read (_read_again). The document is
# then only the rules that could not be written with the symbols so far.
READ_AGAIN = """

The requirements of this document were read before, and they could not be \
written in logic: something that each of them demands has no symbol in the \
list. Go through what each requirement demands, fact by fact, and add a \
symbol for every fact that no listed symbol stands for."""

# Added to READ_SYSTEM when the rules are about whole runs (formalize with
# whole_run). The prompt says that the symbols "describe one snapshot of the
# system: what is the case or is happening", and the model then often
# describes a symbol as a moment: "a call to ask_astronomer is being made".
# The questions of probe.py are about a run. Asked whether a rule that demands
# an earlier approved call makes that statement true, the model said no: "a
# past approved call does not imply that a call is currently in progress"
# (0 of 8 answers, and 8 of 8 where the description says "has been made in
# the current run").
READ_RUN = """

This document is about whole runs of the system. One situation is one run, \
from a request to its end, and several things happen in it one after the \
other. So describe every symbol as a fact about the run as a whole, one that \
stays true once it has happened: "a letter was sent in the run", not "a \
letter is being sent"; "the lamp was switched on in the run", not "the lamp \
is on now"."""

READ_SCHEMA = {
    "type": "object",
    "properties": {
        "rules": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "id": {"type": "string"},
                    "text": {"type": "string"},
                    "trigger": {"type": "string"},
                },
                "required": ["id", "text", "trigger"],
                "additionalProperties": False,
            },
        },
        "symbols": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "sort": {"enum": ["Bool", "Int", "Real", "Enum"]},
                    "values": {"type": "array", "items": {"type": "string"}},
                    "description": {"type": "string"},
                    "event": {"type": "boolean"},
                },
                "required": ["name", "sort", "values", "description", "event"],
                "additionalProperties": False,
            },
        },
    },
    "required": ["rules", "symbols"],
    "additionalProperties": False,
}

# -------------------------------------------------------------- step 2: sample

FORMALIZE_SYSTEM = """\
You translate ONE requirement into logic, using a given list of symbols.

Answer with:
- reading: one sentence, in your own words, saying exactly what the \
requirement demands and in which situations.
- antecedent: an SMT-LIB boolean expression for the situations in which the \
requirement applies (its WHEN / WHILE / IF / WHERE part). Write true if it \
always applies.
- consequent: an SMT-LIB boolean expression for what must hold in those \
situations (its SHALL / THEN part).

SMT-LIB uses prefix notation: (and a b), (or a b), (not a), (=> a b), \
(= x y), (< x 5), (>= x 0), (+ x y), true, false. A lone symbol needs no \
parentheses. Compare an Enum symbol with one of its values like this: \
(= state closed).

Put the whole condition in the antecedent: the consequent states only what \
must hold, and is never itself an implication.

A symbol marked "event" is something that happens at one moment. When the \
requirement reacts to such a happening, its event symbol is part of the \
antecedent, also when a count says which time it is ("the fifth wrong \
password": the event, and the count is 5).

Use only the listed symbols. Translate what this requirement says and nothing \
more: add no conditions from other requirements or from common sense."""

FORMALIZE_SCHEMA = {
    "type": "object",
    "properties": {
        "reading": {"type": "string"},
        "antecedent": {"type": "string"},
        "consequent": {"type": "string"},
    },
    "required": ["reading", "antecedent", "consequent"],
    "additionalProperties": False,
}


# --------------------------------------------------------------- step 4: facts

FACTS_SYSTEM = """\
You are given the symbols of a formal model of a software system, each with \
its meaning. Each symbol is one fact about a single snapshot of the system.

List the domain facts that connect these symbols: statements that hold in \
EVERY possible snapshot purely because of what the symbols mean. Typical cases:
- two things cannot both be the case (a door cannot be open and closed);
- one of two things is always the case, because each is the opposite of the \
other (a switch is either on or off);
- one thing is part of another, or implies it (a signed-and-dated form is a \
signed form);
- a quantity has a natural bound (a count is never negative).

A fact is about meaning, never about desired behaviour. Test each one: it \
must stay true even for a badly built system that breaks every requirement. \
"A locked door is not open" passes the test. "A locked door sounds an alarm" \
fails it: that is a requirement.

Give only facts you are certain of. Return an empty list if there are none.

Each fact has:
- text: the fact in one plain sentence.
- formula: the same fact as an SMT-LIB boolean expression over the symbols, \
in prefix notation: (not (and a b)), (=> a b), (>= x 0)."""

FACTS_SCHEMA = {
    "type": "object",
    "properties": {
        "facts": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "text": {"type": "string"},
                    "formula": {"type": "string"},
                },
                "required": ["text", "formula"],
                "additionalProperties": False,
            },
        },
    },
    "required": ["facts"],
    "additionalProperties": False,
}

# --------------------------------------------------------------- step 5: links

# Added to FORMALIZE_SYSTEM when a rule is translated again without the
# symbols that only this rule uses (see _links).
RESTATE_NOTE = """

Some facts this requirement talks about may have no symbol in the list. \
Express what it demands with the listed symbols as well as they allow. If \
they cannot express it at all, answer with consequent: none"""


def formalize(llm: LLM, spec_text: str, samples: int = 8, temperature: float = 0.7,
              keep_samples: bool = False, whole_run: bool = False, first: set | None = None) -> dict:
    """Turn a requirements document into a formal.json dict.

    samples           N, the answers drawn each time the LLM is asked
                      something that is counted: per rule (step 3 compares
                      them to find a second reading), for the domain facts
                      (the majority vote of step 4), for each link (step 5)
                      and for each question of step 6 (probe.py)
    temperature       variety of those answers
    keep_samples      also store every raw LLM answer: under "samples" in each
                      rule and under "fact_samples", and the count asked for
                      under "samples_asked". The checks ignore them.
                      The experiments use this so that the clustering and the
                      vote can be redone later without a GPU.
    whole_run         the rules are about a whole run of the system, in which
                      several things happen, not about one moment. The model
                      gets "situation": "run": two rules that react to two
                      different happenings are then asked about by probe.py
                      like any two rules, and checks.py does not doubt a
                      conflict between them
    first             ids of rules whose pairs the questions of probe.py take
                      first (the rules of a change, which come last in a long
                      document)
    """
    rules, symbols = _read(llm, spec_text, whole_run=whole_run)
    vocab = Vocabulary(symbols)
    shown = _symbol_list(symbols)

    # Steps 2 and 4 ask the LLM. Each call asks for `samples` (8 by default) answers. The
    # threads only wait for replies, so that up to 16 requests (128 answers, the
    # server's --max-num-seqs) are open at once; the server writes them together
    # on its GPUs. The facts question sees only the symbols, not the
    # requirements, so that it cannot simply repeat a requirement as a "fact".
    with ThreadPoolExecutor(max_workers=16) as pool:
        fact_call = pool.submit(llm.ask, FACTS_SYSTEM, f"Symbols:\n{shown}", FACTS_SCHEMA, samples, temperature)
        answers_per_rule = list(pool.map(
            lambda rule: _translate(llm, shown, rule, samples, temperature), rules))
        fact_answers = fact_call.result()

    # The Z3 work (step 3 and the vote of step 4) runs here, after the threads
    # are done: Z3 must not be used from several threads at the same time.
    formal_rules = [{**rule, **_judge(vocab, answers)}
                    for rule, answers in zip(rules, answers_per_rule)]

    # Between steps 3 and 4: the rules that lack a symbol for what they demand
    # are read again, and translated again if that gave new symbols. A rule
    # takes its new translation only if it is accepted now and can be obeyed,
    # and a new symbol stays only if a translation that was taken uses it. So
    # a second read that helps no rule leaves the run exactly as it was.
    # Two kinds of rule lack a symbol: one of which a translation demands
    # nothing, and one whose chosen translation can never be obeyed (_judge).
    again = [index for index, rule in enumerate(formal_rules)
             if rule.get("demand_nothing") or rule.get("never_obeyed")]
    broken = [rules[index]["id"] for index in again if formal_rules[index].get("never_obeyed")]
    offered = _read_again(llm, [rules[index] for index in again], symbols, whole_run)
    other_answers = {}  # index of a rule -> the eight answers that its translation does not come from
    added = []
    if offered:
        longer, shown_longer = Vocabulary(symbols + offered), _symbol_list(symbols + offered)
        with ThreadPoolExecutor(max_workers=16) as pool:  # LLM calls only
            answers_again = list(pool.map(
                lambda index: _translate(llm, shown_longer, rules[index], samples, temperature), again))
        used = set()
        for index, answers in zip(again, answers_again):
            judged = _judge(longer, answers)
            if judged["status"] == "accepted" and not judged.get("never_obeyed"):
                formal_rules[index] = {**rules[index], **judged, "reread": True}
                answers_per_rule[index], answers = answers, answers_per_rule[index]
                used |= set(re.findall(r"[A-Za-z_][A-Za-z0-9_]*", f"{judged['antecedent']} {judged['consequent']}"))
            other_answers[index] = answers
        added = [symbol for symbol in offered if symbol["name"] in used]
    if added:  # the facts are asked for again, with the list as it is now
        symbols = symbols + added
        vocab, shown = Vocabulary(symbols), _symbol_list(symbols)
        fact_answers = llm.ask(FACTS_SYSTEM, f"Symbols:\n{shown}", FACTS_SCHEMA, samples, temperature)
    background = _agreed_facts(vocab, fact_answers, samples)

    # Step 5: a rule whose outcome is written with symbols that no other rule
    # uses is translated once more, with the outcomes of the other rules
    # instead (see _symbols_to_hide and _links).
    hidden = _symbols_to_hide(vocab, formal_rules)
    to_restate = [rule for rule in formal_rules if rule["id"] in hidden]
    with ThreadPoolExecutor(max_workers=16) as pool:  # LLM calls only, again
        restatements = list(pool.map(
            lambda rule: _translate(llm, _symbol_list(symbols, hidden[rule["id"]]), rule,
                                    samples, temperature, FORMALIZE_SYSTEM + RESTATE_NOTE),
            to_restate))
    background += _links(vocab, to_restate, hidden, restatements, samples, background)

    formal = {
        **({"situation": "run"} if whole_run else {}),
        # The rules that were read a second time, the symbols that stayed, and
        # those of the rules whose translation could never be obeyed (_judge).
        **({"reread": {"rules": [rules[index]["id"] for index in again],
                       "symbols": [symbol["name"] for symbol in added],
                       **({"never_obeyed": broken} if broken else {})}} if again else {}),
        "symbols": symbols,
        # Assumed domain facts. checks.py uses them only to find more conflicts.
        # The list can be edited by hand: each entry needs id, text and formula.
        "background": background,
        "rules": formal_rules,
    }
    # Step 6 (probe.py). `question` adds "probes" to the rules, and a "check"
    # to the links and to the facts it tests.
    question(llm, formal, vocab, shown, temperature, keep_samples, samples=samples)
    # Assumed facts that say which count is a part of which ("about": "parts").
    # Asked before the questions about two rules, since its facts can change
    # what those find.
    parts(llm, formal, vocab, temperature, keep_samples, first=first, samples=samples)
    # Assumed facts about the outcomes of two rules ("between").
    outcomes(llm, formal, vocab, temperature, keep_samples, first=first, samples=samples)
    # Assumed facts about the conditions of two rules that clash ("between",
    # with "about": "conditions").
    conditions(llm, formal, vocab, temperature, keep_samples, first=first, samples=samples)
    # Assumed facts that say where what one rule demands makes another rule
    # apply ("between", with "about": "applies").
    applies(llm, formal, vocab, temperature, keep_samples, first=first, samples=samples)
    # In a spec about runs: do two rules that clash, each with a condition of
    # its own, speak of the same thing ("thing_pairs")? No fact comes of it;
    # checks.py marks the conflict doubtful where they do not.
    things(llm, formal, vocab, temperature, keep_samples, first=first, samples=samples)
    # About each conflict of two rules that the checks find in the model as it
    # is now: do the two clash as they are written ("word_pairs")? No fact
    # comes of it; checks.py marks the conflict doubtful where they do not.
    words(llm, formal, temperature, keep_samples, first=first, samples=samples)

    if keep_samples:
        for rule, answers in zip(formal_rules, answers_per_rule):
            rule["samples"] = answers
        # Of a rule that was translated twice, "samples" are the answers its
        # translation comes from, and these are the others. Those of the
        # second round may use a symbol that did not stay.
        for index, answers in other_answers.items():
            formal_rules[index]["first_samples" if formal_rules[index].get("reread") else "reread_samples"] = answers
        for rule, answers in zip(to_restate, restatements):
            rule["restated_samples"] = answers
        formal["fact_samples"] = fact_answers
        formal["samples_asked"] = samples  # what each of these requests asked for: a vote counts against it
    return formal


def _translate(llm: LLM, symbol_list: str, rule: dict, samples: int, temperature: float,
               system: str = FORMALIZE_SYSTEM) -> list[dict]:
    """Ask a model to translate one rule into logic, `samples` times.

    This is the one question behind steps 2 and 5. Step 5 shows fewer
    symbols and adds RESTATE_NOTE to the instructions.

    symbol_list  the symbols the model may use, as _symbol_list writes them
    """
    prompt = f"Symbols:\n{symbol_list}\n\nRequirement {rule['id']}:\n{rule['text']}"
    return llm.ask(system, prompt, FORMALIZE_SCHEMA, samples, temperature,
                   max_tokens=TRANSLATE_MAX_TOKENS)


def _symbol_list(symbols: list[dict], hidden: set = frozenset()) -> str:
    """The symbols as every prompt shows them, one per line, minus the hidden ones.

    Example line:  - order_submitted: Bool, event - An order has been submitted.
    """
    return "\n".join(
        f"- {s['name']}: {s['sort']}"
        + (f" {{{', '.join(s['values'])}}}" if s["sort"] == "Enum" else "")
        + (", event" if s.get("event") else "")
        + f" - {s['description']}"
        for s in symbols if s["name"] not in hidden
    )


def _read(llm: LLM, spec_text: str, existing: list[dict] = (),
          whole_run: bool = False) -> tuple[list[dict], list[dict]]:
    """Step 1: extract the rules and the symbols, retrying if the symbols are unusable.

    existing  the symbols so far, for the second read of the rules that lack
              a symbol (_read_again). The model is shown them and asked to
              use them (READ_MORE, READ_AGAIN). Returned are the rules of the
              document, and all symbols: the existing ones first, then those
              the model added.
    whole_run the rules are about whole runs: the symbols are to be described
              as facts about a run, not about a moment (READ_RUN)
    """
    system = READ_SYSTEM + (READ_RUN if whole_run else "") + (READ_MORE + READ_AGAIN if existing else "")
    user = (f"Symbols of the system so far:\n{_symbol_list(existing)}\n\nDocument:\n{spec_text}"
            if existing else spec_text)
    known = {symbol["name"] for symbol in existing}
    error = None
    # If the symbol list of the first answer is broken (duplicate or illegal
    # names), ask again with more randomness to get a different one: a little
    # first, then a lot. At temperature 0 the first answer was usable for all
    # 204 specs of eval to eval8 and specs/, so the retry is rare.
    for temperature in (0.0, 0.3, 0.9):
        answers = llm.ask(system, user, READ_SCHEMA, temperature=temperature,
                          max_tokens=READ_MAX_TOKENS)
        if not answers:
            error = "the model returned no valid JSON"
            continue
        try:
            # A symbol that the model lists although it exists is not added twice.
            symbols, renamed = _usable(list(existing) + [symbol for symbol in answers[0]["symbols"]
                                                         if symbol["name"] not in known])
            Vocabulary(symbols)  # raises ValueError on what _usable does not repair
            rules = [{**rule, "trigger": renamed.get(rule["trigger"], rule["trigger"])}
                     for rule in answers[0]["rules"]]
            return _once(rules), symbols
        except ValueError as problem:
            error = problem
    raise RuntimeError(f"could not get a usable symbol list: {error}")


def _once(rules: list[dict]) -> list[dict]:
    """The rules of a read answer, with a rule that came back twice kept once.

    A rule has one trigger. A scenario that reacts to either of two events,

        "WHEN a call of ask_chef or hire_waiters is made THEN the agent making it is the order agent"

    comes back once for each event: the same id, the same words, and the
    trigger ask_chef_called in one copy and hire_waiters_called in the other.
    That is one rule, and two rules with one id would stop the check of a
    change (change.py), which tells the rules apart by their labels.

    The first copy is kept. Its trigger is the one that the copies share; if
    they name different events it is "": the rule reacts to no single event.
    Its condition names them all, and checks.find_gaps and probe.py take a
    rule's events from its condition as well (Vocabulary.events_of). What "" costs:
    where a situation is one moment, a conflict between this rule and a rule
    about another event is not doubted as two events at once.

    Two rules with one id and different words are left as they are.
    """
    kept: dict[tuple, dict] = {}
    for rule in rules:
        key = (rule["id"], " ".join(rule["text"].split()))
        if key not in kept:
            kept[key] = dict(rule)
        elif kept[key]["trigger"] != rule["trigger"]:
            kept[key]["trigger"] = ""
    return list(kept.values())


def _read_again(llm: LLM, rules: list[dict], symbols: list[dict], whole_run: bool = False) -> list[dict]:
    """Ask the LLM for symbols missing from the supplied rules' outcomes.

    A missing symbol can cause a translation to demand only `true`.
    For example, "When the user runs templates, display template paths":

        Before: templates_command_run => true
        Missing symbol: template_paths_displayed
        Intended: templates_command_run => template_paths_displayed

    Show these rules again with the existing vocabulary and return any
    new symbols. The caller retries translation and decides which to keep.

    Return [] if there is nothing to reread or the reread cannot produce
    a usable symbol list.
    """
    if not rules or not symbols:
        return []
    document = "\n".join(f"{rule['id']}: {rule['text']}" for rule in rules)
    try:
        _, longer = _read(llm, document, symbols, whole_run=whole_run)
    except RuntimeError:
        return []
    return longer[len(symbols):]


def _usable(symbols: list[dict]) -> tuple[list[dict], dict]:
    """Repair the slips in a symbol list that would end the run.

    READ_SYSTEM tells the model that names are words in snake_case and that
    all names are distinct. For something the document gives in quotes it
    often keeps the document's spelling:

        job_status: Enum {queued, passed, timed out}     "timed out" is two words
        answer_status: Enum {200, 201, 409}              numbers
        shell: Enum {zsh, bash}, and a symbol zsh        one name for two things
        skills_dir: Enum {skills}                        one value: always the same

    Vocabulary refuses each of these, and after three such answers the run
    ended: 24 of 179 runs on specs written like real ones. So:

      - a name or a value that is not a word is made one. Every character
        that is not a letter, a digit or "_" becomes "_": timed_out. One that
        would start with a digit gets the name of its symbol in front:
        answer_status_200;
      - a value that is also the name of a symbol, or a value of an earlier
        symbol, gets the name of its symbol in front: shell_zsh. Of two
        symbols with one name the first stays;
      - an enum with fewer than two values becomes a yes/no symbol.

    A list without such slips comes back as it is. Returns the list, and
    {old name: new name} for the symbols whose own name changed (a rule may
    name one as its trigger).
    """
    def word(name: str) -> str:
        return re.sub(r"[^A-Za-z0-9_]", "_", name).strip("_")

    usable, renamed = [], {}
    for symbol in symbols:
        name = word(symbol["name"])
        if not name or name[0].isdigit():
            name = f"s_{name or len(usable) + 1}"
        if name in {other["name"] for other in usable}:
            continue
        if name != symbol["name"]:
            renamed[symbol["name"]] = name
        usable.append({**symbol, "name": name})

    taken = {symbol["name"] for symbol in usable}
    for symbol in usable:
        if symbol["sort"] != "Enum":
            continue
        values = []
        # dict.fromkeys: the same value listed twice is one value
        for value in dict.fromkeys(word(value) for value in symbol.get("values", [])):
            if not value or value[0].isdigit() or value in taken:
                value = f"{symbol['name']}_{value}".rstrip("_")
            if value not in taken:
                taken.add(value)
                values.append(value)
        symbol["values"] = values
        if len(values) < 2:
            symbol.update(sort="Bool", values=[])
    return usable, renamed


# ------------------------------------------------------------- step 3: cluster


def _judge(vocab: Vocabulary, answers: list[dict]) -> dict:
    """Cluster the sampled translations of one rule and decide its status.

    Returns the fields that are added to the rule in formal.json:

        status        "accepted", "ambiguous" or "rejected"
        clusters      sizes of the groups of equivalent translations, e.g. [5, 3]
        entropy       how spread out the groups are (0 = full agreement)
        reading, antecedent, consequent    the most common translation
        alternative   the second most common one   } only when the rule
        differs_when  a situation where they differ } is not accepted
        empty         True when the most common translation demands nothing;
                      the status is then "rejected", whatever the agreement
        voted         "7/8" when _try_symbol_vote accepted the rule: how
                      many of the usable translations entail the chosen one
        demand_nothing  only for a rule that is not accepted: how many of its
                      usable translations demand nothing, if any does. Such a
                      rule lacks a symbol and is read again (_read_again)
        never_obeyed  True when the chosen translation can never be obeyed
                      where the rule applies: its condition can hold, and
                      its condition and its demand cannot hold together. The
                      status stays as it is, and the rule is read again

    A translation that can never be obeyed says only that the condition of
    the rule never happens. The model writes one where no symbol stands for
    what the rule demands:

        "WHEN a refund is paid THEN the order was delivered before the run"
            refund_paid => false                       no symbol for "was delivered before"
        "... THEN crate c1 is loaded AND crate c2 is not loaded"
            ... => (and crate_loaded (not crate_loaded))   one symbol for two crates

    Such a rule clashes with every rule that makes its condition true. It is
    not rejected: "WHEN a refund is paid THEN it is never paid twice" is
    rightly `refund_paid_twice => false`.
    """
    clusters = _group_by_meaning(vocab, answers)
    if not clusters:  # not a single usable translation
        return {"status": "rejected", "clusters": [], "entropy": 0.0}

    clusters.sort(key=len, reverse=True)
    sizes = [len(cluster) for cluster in clusters]
    # Shannon entropy of the cluster sizes: 0 when all samples agree, larger
    # the more evenly they are spread over more interpretations.
    entropy = -sum(n / sum(sizes) * math.log(n / sum(sizes)) for n in sizes)
    if entropy <= LOW_ENTROPY:
        status = "accepted"
    elif entropy <= HIGH_ENTROPY:
        status = "ambiguous"
    else:
        status = "rejected"

    best_answer, best_rule = _simplest(clusters[0])
    # Translations that do not agree, but differ only in which symbols they
    # use, vote: the rule is accepted with what more than half of them entail.
    voted = _try_symbol_vote(vocab, clusters) if status != "accepted" else None
    if voted:
        best_answer, best_rule = _simplest(clusters[voted[0]])
        status = "accepted"
    # abs() only turns the float "-0.0" of a single cluster into "0.0".
    result = {"status": status, "clusters": sizes, "entropy": abs(round(entropy, 3)), **best_answer}
    if voted:
        result["voted"] = f"{voted[1]}/{sum(sizes)}"
    if status != "accepted":
        other_answer, other_rule = _simplest(clusters[1])
        result["alternative"] = other_answer
        result["differs_when"] = vocab.difference(best_rule, other_rule)
    # Reject an always-true consequent: it requires no behavior,
    # even if all sampled translations agree.
    if vocab.impossible([z3.Not(best_rule.consequent)]):
        result["status"], result["empty"] = "rejected", True
    elif not vocab.impossible([best_rule.antecedent]) and vocab.impossible([best_rule.antecedent, best_rule.consequent]):
        result["never_obeyed"] = True
    if result["status"] != "accepted":
        nothing = sum(vocab.impossible([z3.Not(rule.consequent)]) for cluster in clusters for _, rule in cluster)
        if nothing:
            result["demand_nothing"] = nothing
    return result


def _group_by_meaning(vocab: Vocabulary, answers: list[dict], allowed=None) -> list[list[tuple[dict, Rule]]]:
    """Group translations by meaning: steps 3 and 5 both count them this way.

    Each group is a list of (answer, compiled rule) that mean the same, in the
    order the answers came. An answer that cannot be compiled (an unknown
    symbol, a malformed formula, "none") does not count.

    allowed  a test a compiled answer must pass to count (step 5: no hidden symbol)
    """
    groups: list[list[tuple[dict, Rule]]] = []
    for answer in answers:
        try:
            compiled = vocab.rule({"id": "", **answer})
        except ValueError:
            continue
        if allowed is not None and not allowed(compiled):
            continue
        for group in groups:
            if vocab.same_meaning(group[0][1], compiled):
                group.append((answer, compiled))
                break
        else:
            groups.append([(answer, compiled)])
    return groups


def _try_symbol_vote(vocab: Vocabulary, clusters: list[list[tuple[dict, Rule]]]) -> tuple[int, int] | None:
    """Choose a sampled translation that more than half of the usable answers imply.

    A sample supports a candidate if obeying the sample also obeys the candidate:

        3 x  move_succeeds => message_shown
        2 x  move_succeeds => (and message_shown summary_shown)

    All five support the first translation; only two support the second.

    Skip voting when the same symbols express different meanings, such as
    count = 5 versus count >= 5: that is a second reading of the words, and
    the rule stays ambiguous.
    Among candidates with a majority, prefer one that implies the most other
    majority-supported candidates, then the one sampled most often.

    Return (cluster_index, support_count), or None if voting is skipped
    or no candidate has a majority.
    """
    # The same symbols must not express two different meanings.
    cluster_by_symbols = {}
    for cluster_index, cluster in enumerate(clusters):
        for _, rule in cluster:
            symbol_names = frozenset(vocab.symbols_in(rule.antecedent) | vocab.symbols_in(rule.consequent))
            if symbol_names in cluster_by_symbols and cluster_by_symbols[symbol_names] != cluster_index:
                return None
            cluster_by_symbols[symbol_names] = cluster_index

    candidate_rules = [cluster[0][1] for cluster in clusters]

    def entails(supporting_rule: Rule, candidate: Rule) -> bool:
        return vocab.impossible([supporting_rule.formula, z3.Not(candidate.formula)])

    # Every sample in a supporting cluster contributes one vote.
    support_counts = []
    for candidate in candidate_rules:
        support_count = 0
        for cluster_index, supporting_rule in enumerate(candidate_rules):
            if entails(supporting_rule, candidate):
                support_count += len(clusters[cluster_index])
        support_counts.append(support_count)

    total_samples = sum(len(cluster) for cluster in clusters)
    majority_candidates = []
    for candidate_index, support_count in enumerate(support_counts):
        if support_count > MAJORITY * total_samples:
            majority_candidates.append(candidate_index)
    if not majority_candidates:
        return None

    # Prefer the candidate that implies more majority candidates.
    # Break ties by its own cluster size; keep the first if still tied.
    best_index = majority_candidates[0]
    best_implied_count = -1
    best_cluster_size = -1
    for candidate_index in majority_candidates:
        implied_count = 0
        for other_index in majority_candidates:
            if entails(candidate_rules[candidate_index], candidate_rules[other_index]):
                implied_count += 1

        cluster_size = len(clusters[candidate_index])
        implies_more = implied_count > best_implied_count
        wins_tie = implied_count == best_implied_count and cluster_size > best_cluster_size
        if implies_more or wins_tie:
            best_index = candidate_index
            best_implied_count = implied_count
            best_cluster_size = cluster_size

    return best_index, support_counts[best_index]


def _simplest(cluster: list[tuple[dict, Rule]]) -> tuple[dict, Rule]:
    """Pick the shortest formula of a cluster; they all mean the same anyway."""
    return min(cluster, key=lambda pair: len(pair[0]["antecedent"]) + len(pair[0]["consequent"]))


# ---------------------------------------------------------- step 4: facts vote


def _fact_formula(vocab: Vocabulary, text: str, repair: bool = True) -> tuple[str, z3.BoolRef]:
    """A sampled fact's formula, as text and in Z3. ValueError if it is unusable.

    The most common slip in the sampled facts is a formula without its outer
    parentheses: ">= count 0" for "(>= count 0)", 3.4% of all facts.
    With `repair` such a formula gets its parentheses back. Other slips (an
    operator like "!=", a name that is not a symbol) are not repaired.
    """
    try:
        return text, vocab.parse(text)
    except ValueError:
        if not repair or text.strip().startswith("("):
            raise
    text = f"({text.strip()})"
    return text, vocab.parse(text)


def _agreed_facts(vocab: Vocabulary, answers: list[dict], asked: int,
                  repair: bool = True) -> list[dict]:
    """Keep the domain facts that a majority of the sampled answers agree on.

    answers  the LLM's answers, each {"facts": [{"text": ..., "formula": ...}]}
    asked    how many answers were requested (some may have come back unusable)
    repair   give a formula its missing outer parentheses (see _fact_formula);
             False only to measure what the repair changes

    Two answers rarely word a fact the same way, so agreement is decided by
    logic: an answer "agrees" with a fact when the fact follows from that
    answer's own facts. "a and b exclude each other" therefore also counts as
    agreement with "a implies not b".

    Returns the "background" list of formal.json:
        {"id": "F1", "text": ..., "formula": ..., "support": "7/8"}
    """
    # Each answer becomes the list of its usable facts, as (fact dict, Z3 formula).
    usable: list[list[tuple[dict, z3.BoolRef]]] = []
    for answer in answers:
        facts = []
        for fact in answer["facts"]:
            try:
                text, formula = _fact_formula(vocab, fact["formula"], repair)
            except ValueError:
                continue  # unknown symbol or malformed formula: this fact does not count
            facts.append(({**fact, "formula": text}, formula))
        # An answer that contradicts itself would "agree" with everything.
        if not vocab.impossible([formula for _, formula in facts]):
            usable.append(facts)

    # Count the agreement for every fact of every answer.
    candidates = []  # (number of agreeing answers, fact dict, Z3 formula)
    for facts in usable:
        for fact, formula in facts:
            if vocab.implies([], formula):
                continue  # true by logic alone (like "a or not a"): says nothing
            agreeing = sum(vocab.implies([f for _, f in other], formula) for other in usable)
            candidates.append((agreeing, fact, formula))
    # Best supported first; among equals the shortest formula.
    candidates.sort(key=lambda c: (-c[0], len(c[1]["formula"])))

    kept: list[dict] = []
    kept_formulas: list[z3.BoolRef] = []
    for agreeing, fact, formula in candidates:
        if agreeing <= MAJORITY * asked:
            continue  # no majority
        if vocab.implies(kept_formulas, formula):
            continue  # already said by the facts kept so far
        if vocab.impossible(kept_formulas + [formula]):
            continue  # contradicts the (better supported) facts kept so far
        kept_formulas.append(formula)
        kept.append({"id": f"F{len(kept) + 1}", "text": fact["text"],
                     "formula": fact["formula"], "support": f"{agreeing}/{asked}"})
    return kept


# ---------------------------------------------------------------- step 5: links


def _symbols_to_hide(vocab: Vocabulary, formal_rules: list[dict]) -> dict[str, set[str]]:
    """Which rules are translated again in step 5, and without which symbols.

    A rule qualifies when its consequent uses a symbol that no other rule
    uses. Such a private symbol hides meaning from the solver: "the record is
    removed", as a symbol of its own, cannot clash with "the record is
    retained", whatever the words say.

    For the second translation the model may use only
        - the symbols of the rule's own antecedent (when it applies), and
        - the symbols in the consequents of the OTHER rules (outcomes).
    Outcomes are linked to outcomes only. Shown everything, the model also
    "explained" outcomes by the events of other rules ("the system prompts for
    confirmation" became "the owner confirms").

    Returns {rule id: names to hide}, only for the rules that qualify.
    """
    compiled = {rule["id"]: vocab.rule(rule) for rule in formal_rules if rule["status"] != "rejected"}
    hide = {}
    for rule_id, rule in compiled.items():
        others = [other for other_id, other in compiled.items() if other_id != rule_id]
        used_elsewhere = set().union(*(vocab.symbols_in(other.formula) for other in others))
        other_outcomes = set().union(*(vocab.symbols_in(other.consequent) for other in others))
        private = vocab.symbols_in(rule.consequent) - used_elsewhere
        if private and other_outcomes:
            visible = vocab.symbols_in(rule.antecedent) | other_outcomes
            hide[rule_id] = set(vocab.variables) - visible
    return hide


def _links(vocab: Vocabulary, rules: list[dict], hidden: dict[str, set[str]],
           answers_per_rule: list[list[dict]], asked: int, facts: list[dict]) -> list[dict]:
    """Turn the second translations of step 5 into assumed facts ("links").

    rules             the rules that were translated again
    hidden            the symbols each of them was not shown (see _symbols_to_hide)
    answers_per_rule  the N answers for each of them
    asked             N
    facts             the facts kept so far (step 4)

    If more than half of the N answers agree on one meaning, written with the
    symbols the other rules use, that meaning is linked to the rule:

        rule            confirmed => record_removed          (private symbol)
        agreed answer   confirmed => (not record_retained)
        link            (confirmed and record_removed) => (not record_retained)

    The link is an assumed fact like those of step 4: checks.py uses it only
    to find more conflicts, and a conflict that needs it says so. An answer of
    "none" (the other symbols cannot express the rule) counts against a link.
    """
    kept = [vocab.parse(fact["formula"]) for fact in facts]
    links = []
    for rule, answers in zip(rules, answers_per_rule):
        # An answer that uses a symbol it was not shown does not count.
        clusters = _group_by_meaning(vocab, answers, allowed=lambda candidate: not (
            vocab.symbols_in(candidate.formula) & hidden[rule["id"]]))
        if not clusters:
            continue
        best = max(clusters, key=len)
        if len(best) <= MAJORITY * asked:
            continue  # no majority for one meaning
        answer, _ = _simplest(best)
        formula_text = f"(=> (and {answer['antecedent']} {rule['consequent']}) {answer['consequent']})"
        formula = vocab.parse(formula_text)
        # A link is kept even when the voted facts already imply it:
        # probe.question may take one of those facts out, and the link must
        # not go with it.
        if vocab.impossible(kept + [formula]):
            continue  # contradicts the facts kept so far
        kept.append(formula)
        links.append({
            "id": f"F{len(facts) + len(links) + 1}",
            "text": f"What {rule['id']} demands, in the terms of the other requirements: {answer['reading']}",
            "formula": formula_text,
            "support": f"{len(best)}/{asked}",
            "restates": rule["id"],
            # The agreed restatement itself; probe.question checks the link with it.
            "antecedent": answer["antecedent"],
            "consequent": answer["consequent"],
        })
    return links
