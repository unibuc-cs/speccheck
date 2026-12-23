"""Turn the text of a spec into formal.json (stage 1). LLM and Z3.

There are six steps. Z3 only answers questions about formulas ("can any situation
tell these two apart?"); this module does the grouping, voting and counting. N is
`samples`, 8 by default (speccheck --samples).

    1. read     one LLM call lists the atomic rules of the document, each with the
                event it reacts to (its trigger), and the symbols needed (_read)
    2. sample   the LLM translates each rule into logic N times, independently
                (_translate)
    3. cluster  translations that Z3 can't tell apart form a group (_judge). Nearly
                all in one group: the rule is accepted. Two camps: it's ambiguous,
                and probe.ask_about_each_rule asks about the second camp's reading. Scattered,
                or the chosen one demands nothing: rejected. Translations that
                differ only in their symbols vote first (_try_symbol_vote), and a
                rule that lacks a symbol for its demand is read again on its own
                and translated with the longer list (_read_again)
    4. facts    the LLM lists N times the domain facts that connect the symbols ("a
                door cannot be open and closed"); a fact stays when Z3 proves it
                follows from more than half of the answers (_agreed_facts)
    5. links    a rule whose outcome has a symbol no other rule uses ("remove the
                record") is translated N more times, with only the other rules'
                outcomes ("the record is retained"). A meaning most answers agree
                on ("not retained") becomes an assumed fact, a link (_links)
    6. probe    small questions about concrete situations, each asked N times;
                the majority counts (probe.py lists them)

The prompts below are generic: nothing in this file is about any one spec.
"""

import math
import re
import unicodedata
from collections import Counter

import z3

from .checks import more_than_half
from .llm import LLM, TEXT, array_schema, in_threads, object_schema
from .logic import Rule, Vocabulary
from .probe import (ask_about_each_rule, ask_clash_in_words, ask_conditions_together, ask_demand_meets_condition,
                    ask_demands_together, ask_part_of_count, ask_same_thing)

# Entropy thresholds for the cluster step (natural logarithm).
# With 8 samples:  8/0 -> 0.00, 7/1 -> 0.38   accepted
#                  6/2 -> 0.56, 5/3 -> 0.66   ambiguous
#                  4/2/2 -> 1.04              rejected
LOW_ENTROPY = 0.4
HIGH_ENTROPY = 1.0

# The longest answer _read may write. The model copies every requirement word for
# word and lists every symbol, so the answer grows with the document: 16,799 tokens
# for the 100-requirement spec in experiments/sets/size2, about 170 per requirement.
# An answer that's cut off isn't valid JSON, and the whole run fails.
# The server sets the upper bound: the prompt and the answer together must fit in
# its context window (--max-model-len 32768 in experiments/slurm/serve.sbatch), and
# vLLM refuses a request that asks for more. 24576 leaves 8192 tokens for the prompt
# (the instructions and the document) and is enough for about 140 requirements. On
# a server with a smaller window, lower it.
READ_MAX_TOKENS = 24576

# The longest answer allowed for one translation of one rule (_translate, steps 2
# and 5). Such an answer is one sentence and two formulas: the longest of the
# 99,452 saved in experiments/results/ has 652 characters, about 200 tokens. The
# default of llm.ask, 4096, would reserve room that's never used.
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

# Added to READ_SYSTEM when the rules are read with symbols that already exist: the
# second read of the rules that lack a symbol (_read_again, which adds READ_AGAIN
# after it). The user message then starts with those symbols.
# The second paragraph is there because the list tempts the model to tie a rule to a
# listed event that the rule doesn't name: for "WHEN a person is younger than 17
# THEN ..." it gave the listed event "a person registers" as the trigger.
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

# Added after READ_MORE for the second read (_read_again). The document is then
# just the rules that couldn't be written with the symbols so far.
READ_AGAIN = """

The requirements of this document were read before, and they could not be \
written in logic: something that each of them demands has no symbol in the \
list. Go through what each requirement demands, fact by fact, and add a \
symbol for every fact that no listed symbol stands for."""

# Added to READ_SYSTEM when the rules are about whole runs (formalize with
# whole_run). READ_SYSTEM speaks of "one snapshot of the system", so the model
# describes a symbol as a moment: "a call to ask_astronomer is being made". But
# probe.py asks about a run, and in a run a rule that demands an earlier call
# doesn't make that statement true. The second paragraph keeps an order: without
# it, "the letter was sent before the payment" became "the letter was sent in the
# run", and a rule that sends the letter once, after the payment, agreed with it.
READ_RUN = """

This document is about whole runs of the system. One situation is one run, \
from a request to its end, and several things happen in it one after the \
other. So describe every symbol as a fact about the run as a whole, one that \
stays true once it has happened: "a letter was sent in the run", not "a \
letter is being sent"; "the lamp was switched on in the run", not "the lamp \
is on now".

When a rule says in which order two things happen in the run (before, after, \
earlier, then, first, last), the order is a fact of its own, with a symbol of \
its own: "the letter was sent before the payment was made in the run". Use one \
symbol for one order, whichever words say it: "the payment was made after the \
letter was sent" is the same fact. How many times something happens in a run \
is a quantity: "the letter was sent once"."""

# Added to FACTS_SYSTEM when the rules are about whole runs: the facts that tie an
# order to what happened in the run, so that "the letter was sent before the
# payment" also says that both happened.
FACTS_RUN = """

The symbols describe whole runs of the system: a run goes from a request to \
its end, and several things happen in it one after the other. Facts about \
the order of things in a run are typical too:
- if one thing came before another in a run, both happened in it;
- something that happens only once in a run comes either before or after \
another thing, not both;
- nothing happens after the last thing of a run."""

READ_SCHEMA = object_schema(
    rules=array_schema(object_schema(id=TEXT, text=TEXT, trigger=TEXT)),
    symbols=array_schema(object_schema(name=TEXT, sort={"enum": ["Bool", "Int", "Real", "Enum"]},
                                       values=array_schema(TEXT), description=TEXT, event={"type": "boolean"})))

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

FORMALIZE_SCHEMA = object_schema(reading=TEXT, antecedent=TEXT, consequent=TEXT)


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

FACTS_SCHEMA = object_schema(facts=array_schema(object_schema(text=TEXT, formula=TEXT)))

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

    samples       N: how many answers to draw each time the LLM is asked something we
                  count (each rule, the facts, each link, each question of probe.py)
    temperature   the variety of those answers
    keep_samples  also store every raw answer ("samples" in each rule, "fact_samples",
                  "samples_asked"), so the experiments can redo the clustering and the
                  vote without a GPU; the checks ignore them
    whole_run     the rules are about whole runs of the system, in which several things
                  happen, not about one moment. The model gets "situation": "run", so
                  probe.py also asks about two rules that react to two different
                  events, and checks.py doesn't doubt a conflict between them
    first         the ids of a change's rules, which come last in a long document:
                  probe.py asks about their pairs first, and some questions only theirs
    """
    rules, symbols = _read(llm, spec_text, whole_run=whole_run)
    vocab = Vocabulary(symbols)
    shown = _symbol_list(symbols)
    facts_system = FACTS_SYSTEM + (FACTS_RUN if whole_run else "")

    # Steps 2 and 4 ask the LLM all at once (llm.in_threads), `samples` answers per
    # call. The facts question sees only the symbols, not the requirements, so it
    # can't just repeat a requirement as a "fact".
    def ask(rule: dict | None) -> list[dict]:
        if rule is None:
            return llm.ask(facts_system, f"Symbols:\n{shown}", FACTS_SCHEMA, samples, temperature)
        return _translate(llm, shown, rule, samples, temperature)

    fact_answers, *answers_per_rule = in_threads(ask, [None, *rules])

    # Z3 mustn't run in the threads, so step 3 runs here, after them (and the vote
    # of step 4 further down).
    formal_rules = [{**rule, **_judge(vocab, answers)}
                    for rule, answers in zip(rules, answers_per_rule)]

    # Between steps 3 and 4, the rules that lack a symbol for what they demand are
    # read again. There are two kinds (_judge): a rule that isn't accepted and has
    # translations that demand nothing, and a rule whose chosen translation can never
    # be obeyed. If the second read gives new symbols, those rules are translated
    # again. A rule takes its new translation only if it's accepted now and can be
    # obeyed, and a new symbol stays only if a translation that was taken uses it.
    # So a second read that helps no rule leaves the run exactly as it was.
    again = [index for index, rule in enumerate(formal_rules)
             if rule.get("demand_nothing") or rule.get("never_obeyed")]
    broken = [rules[index]["id"] for index in again if formal_rules[index].get("never_obeyed")]
    offered = _read_again(llm, [rules[index] for index in again], symbols, whole_run)
    other_answers = {}  # index of a rule -> the answers its translation doesn't come from
    added = []
    if offered:
        longer, shown_longer = Vocabulary(symbols + offered), _symbol_list(symbols + offered)
        answers_again = in_threads(
            lambda index: _translate(llm, shown_longer, rules[index], samples, temperature), again)
        used = set()
        for index, answers in zip(again, answers_again):
            judged = _judge(longer, answers)
            if judged["status"] == "accepted" and not judged.get("never_obeyed"):
                formal_rules[index] = {**rules[index], **judged, "reread": True}
                answers_per_rule[index], answers = answers, answers_per_rule[index]
                used |= set(re.findall(r"[A-Za-z_][A-Za-z0-9_]*", f"{judged['antecedent']} {judged['consequent']}"))
            other_answers[index] = answers
        added = [symbol for symbol in offered if symbol["name"] in used]
    if added:  # ask for the facts again, with the longer list
        symbols = symbols + added
        vocab, shown = Vocabulary(symbols), _symbol_list(symbols)
        fact_answers = llm.ask(facts_system, f"Symbols:\n{shown}", FACTS_SCHEMA, samples, temperature)
    background = _agreed_facts(vocab, fact_answers, samples)

    # Step 5: a rule whose outcome uses symbols that no other rule uses is translated
    # again, with the other rules' outcomes instead (_symbols_to_hide, _links).
    hidden = _symbols_to_hide(vocab, formal_rules)
    to_restate = [rule for rule in formal_rules if rule["id"] in hidden]
    restatements = in_threads(
        lambda rule: _translate(llm, _symbol_list(symbols, hidden[rule["id"]]), rule,
                                samples, temperature, FORMALIZE_SYSTEM + RESTATE_NOTE), to_restate)
    background += _links(vocab, to_restate, hidden, restatements, samples, background)

    formal = {
        **({"situation": "run"} if whole_run else {}),
        # The rules that were read a second time, the symbols that stayed, and the
        # rules among them whose translation could never be obeyed (_judge).
        **({"reread": {"rules": [rules[index]["id"] for index in again],
                       "symbols": [symbol["name"] for symbol in added],
                       **({"never_obeyed": broken} if broken else {})}} if again else {}),
        "symbols": symbols,
        # The assumed facts. checks.py uses them to find more conflicts and to mark
        # findings doubtful, never to remove one. You can edit the list by hand:
        # each entry needs an id, a text and a formula.
        "background": background,
        "rules": formal_rules,
    }
    # Step 6 (probe.py's header says what each question adds to the model). `ask_part_of_count`
    # comes before the questions about two rules, because its facts can change what
    # those find. `ask_clash_in_words` comes last: it asks about the conflicts that the checks
    # find in the model as it stands by then.
    ask_about_each_rule(llm, formal, vocab, shown, temperature, keep_samples, samples=samples)
    ask_part_of_count(llm, formal, vocab, temperature, keep_samples, first=first, samples=samples)
    ask_demands_together(llm, formal, vocab, temperature, keep_samples, first=first, samples=samples)
    ask_conditions_together(llm, formal, vocab, temperature, keep_samples, first=first, samples=samples)
    ask_demand_meets_condition(llm, formal, vocab, temperature, keep_samples, first=first, samples=samples)
    ask_same_thing(llm, formal, vocab, temperature, keep_samples, first=first, samples=samples)
    ask_clash_in_words(llm, formal, temperature, keep_samples, first=first, samples=samples)

    if keep_samples:
        for rule, answers in zip(formal_rules, answers_per_rule):
            rule["samples"] = answers
        # For a rule translated twice, "samples" holds the answers its translation
        # comes from, and this key the others. Answers of the second round may use
        # a symbol that didn't stay.
        for index, answers in other_answers.items():
            formal_rules[index]["first_samples" if formal_rules[index].get("reread") else "reread_samples"] = answers
        for rule, answers in zip(to_restate, restatements):
            rule["restated_samples"] = answers
        formal["fact_samples"] = fact_answers
        formal["samples_asked"] = samples  # the answers each request asked for; a vote counts against this
    return formal


def _translate(llm: LLM, symbol_list: str, rule: dict, samples: int, temperature: float,
               system: str = FORMALIZE_SYSTEM) -> list[dict]:
    """Ask the model to translate one rule into logic, `samples` times.

    This is the one question behind steps 2 and 5. Step 5 shows fewer symbols
    and adds RESTATE_NOTE to the instructions.

    symbol_list  the symbols the model may use, as _symbol_list writes them
    """
    prompt = f"Symbols:\n{symbol_list}\n\nRequirement {rule['id']}:\n{rule['text']}"
    return llm.ask(system, prompt, FORMALIZE_SCHEMA, samples, temperature,
                   max_tokens=TRANSLATE_MAX_TOKENS)


def _symbol_list(symbols: list[dict], hidden: set = frozenset()) -> str:
    """Return the symbols as every prompt shows them, one per line, minus the hidden ones.

    Example line:  - order_submitted: Bool, event - An order has been submitted.
    In a list where two spellings would merge, a value says how it's written (_repair_symbols):
                   - change_name: Enum {add_hyphen_auth (written "add-auth"), add_space_auth (written "add auth"), refactor} - ...
    """
    def value(symbol: dict, name: str) -> str:
        spelling = symbol.get("spellings", {}).get(name)
        return f'{name} (written "{spelling}")' if spelling else name

    return "\n".join(
        f"- {s['name']}: {s['sort']}"
        + (f" {{{', '.join(value(s, v) for v in s['values'])}}}" if s["sort"] == "Enum" else "")
        + (", event" if s.get("event") else "")
        + f" - {s['description']}"
        for s in symbols if s["name"] not in hidden
    )


def _read(llm: LLM, spec_text: str, existing: list[dict] = (),
          whole_run: bool = False) -> tuple[list[dict], list[dict]]:
    """Ask the LLM for the rules and the symbols of a document (step 1), and return both.

    The symbols come back with `existing` first, then those the model added. If the
    answer isn't valid JSON, or its symbols are unusable, we ask again.

    existing   the symbols so far, for the second read (_read_again): the model is
               shown them and asked to use them (READ_MORE, READ_AGAIN)
    whole_run  describe the symbols as facts about a run, not a moment (READ_RUN)
    """
    system = READ_SYSTEM + (READ_RUN if whole_run else "") + (READ_MORE + READ_AGAIN if existing else "")
    user = (f"Symbols of the system so far:\n{_symbol_list(existing)}\n\nDocument:\n{spec_text}"
            if existing else spec_text)
    known = {symbol["name"] for symbol in existing}
    error = None
    # If the answer isn't valid JSON, or its symbols are broken in a way _repair_symbols
    # can't repair, ask again with more randomness to get a different one: a little
    # first, then a lot. At temperature 0 the first answer was usable for all 204
    # specs of eval to eval8 and specs/, so a retry is rare.
    for temperature in (0.0, 0.3, 0.9):
        answers = llm.ask(system, user, READ_SCHEMA, temperature=temperature,
                          max_tokens=READ_MAX_TOKENS)
        if not answers:
            error = "the model returned no valid JSON"
            continue
        try:
            # A symbol the model lists again although it exists isn't added twice.
            symbols, renamed = _repair_symbols(list(existing) + [symbol for symbol in answers[0]["symbols"]
                                                         if symbol["name"] not in known])
            Vocabulary(symbols)  # raises ValueError on what _repair_symbols does not repair
            rules = [{**rule, "trigger": renamed.get(rule["trigger"], rule["trigger"])}
                     for rule in answers[0]["rules"]]
            return _drop_duplicate_rules(rules), symbols
        except ValueError as problem:
            error = problem
    raise RuntimeError(f"could not get a usable symbol list: {error}")


def _drop_duplicate_rules(rules: list[dict]) -> list[dict]:
    """Return the rules of a read answer, with a rule that came back twice kept once.

    A rule has one trigger, so a scenario that reacts to either of two events ("WHEN a
    call of ask_chef or hire_waiters is made THEN ...") comes back once for each, with
    the same id and the same words. That's one rule, and two rules with one id would
    stop the check of a change, which tells the rules apart by their labels.
    """
    kept: dict[tuple, dict] = {}
    for rule in rules:
        key = (rule["id"], " ".join(rule["text"].split()))  # one id with other words: two rules, left as they are
        if key not in kept:
            kept[key] = dict(rule)
        elif kept[key]["trigger"] != rule["trigger"]:
            # The first copy then reacts to no single event. Its condition names them
            # all, and checks.find_gaps and probe.py look there too (Vocabulary.events_of).
            # The cost: where a situation is one moment, its conflict with a rule about
            # another event isn't doubted as two events at once.
            kept[key]["trigger"] = ""
    return list(kept.values())


def _read_again(llm: LLM, rules: list[dict], symbols: list[dict], whole_run: bool = False) -> list[dict]:
    """Ask the LLM for the symbols that the given rules' demands lack, and return the new ones.

    Without a symbol for its demand, a translation demands nothing, or something that
    can never be obeyed: "When the user runs templates, display template paths" becomes
    `templates_command_run => true`. The caller translates the rules again and decides
    what to keep. Return [] if there's nothing to read again, or no usable symbol list.
    """
    if not rules or not symbols:
        return []
    document = "\n".join(f"{rule['id']}: {rule['text']}" for rule in rules)
    try:
        _, longer = _read(llm, document, symbols, whole_run=whole_run)
    except RuntimeError:
        return []
    return longer[len(symbols):]


def _repair_symbols(symbols: list[dict]) -> tuple[list[dict], dict]:
    """Repair the slips in a symbol list that would end the run.

    For something the document puts in quotes, the model often keeps the document's
    spelling, and Vocabulary refuses the list:

        job_status: Enum {queued, passed, timed out}     "timed out" is two words
        answer_status: Enum {200, 201, 409}              numbers
        shell: Enum {zsh, bash}, and a symbol zsh        one name for two things
        skills_dir: Enum {skills}                        one value: always the same
        change_name: Enum {add-auth, add auth}           two spellings, one word: add_auth

    Return the repaired list, and {old name: new name} for each symbol whose own name
    changed (a rule may name it as its trigger). A list without slips comes back as is.
    """
    def word(name: str) -> str:  # every character that isn't a letter, a digit or "_" becomes "_": timed_out
        return re.sub(r"[^A-Za-z0-9_]", "_", name).strip("_")

    def spelled(name: str) -> str:  # each mark is named: "add-auth!" -> add_hyphen_auth_exclamation_mark
        marks = {" ": "space", "-": "hyphen", "_": "underscore", ".": "dot", "/": "slash"}
        named = re.sub(r"[^A-Za-z0-9]",
                       lambda mark: f" {marks.get(mark[0]) or unicodedata.name(mark[0], 'mark').lower()} ", name)
        return re.sub(r"[^A-Za-z0-9]+", "_", named).strip("_")

    usable, renamed = [], {}
    for symbol in symbols:
        name = word(symbol["name"])
        if not name or name[0].isdigit():
            name = f"s_{name or len(usable) + 1}"
        if name in {other["name"] for other in usable}:
            continue  # of two symbols with one name, the first stays
        if name != symbol["name"]:
            renamed[symbol["name"]] = name
        usable.append({**symbol, "name": name})

    taken = {symbol["name"] for symbol in usable}
    for symbol in usable:
        if symbol["sort"] != "Enum":
            continue
        listed = list(dict.fromkeys(symbol.get("values", [])))  # the same value listed twice is one value
        # Two spellings that come out as one word stay two values, each named with its
        # marks spelled out: "add-auth", "add auth" -> add_hyphen_auth, add_space_auth.
        # A number or the plain word would read as another name (add_auth_2: "add-auth-2").
        count = Counter(word(spelling) for spelling in listed)
        merging = any(number > 1 for base, number in count.items() if base)
        values, spellings = [], dict(symbol.get("spellings", {}))
        for spelling in listed:
            value = spelled(spelling) if word(spelling) and count[word(spelling)] > 1 else word(spelling)
            # A value that would start with a digit, or is already a name or a value,
            # gets its symbol's name in front: answer_status_200, shell_zsh.
            if not value or value[0].isdigit() or value in taken:
                value = f"{symbol['name']}_{value}".rstrip("_")
            if value not in taken:
                taken.add(value)
                values.append(value)
                if merging and value != spelling:  # in such a list, each value says how it's written
                    spellings[value] = spelling
        symbol["values"] = values
        spellings = {value: spellings[value] for value in values if value in spellings}
        symbol.pop("spellings", None)
        if len(values) < 2:  # an enum needs two values: this one becomes a yes/no symbol
            symbol.update(sort="Bool", values=[])
        elif spellings:
            symbol["spellings"] = spellings  # _symbol_list and logic.describe show them
    return usable, renamed


# ------------------------------------------------------------- step 3: cluster


def _judge(vocab: Vocabulary, answers: list[dict]) -> dict:
    """Group the sampled translations of one rule by meaning, and decide its status.

    Return the fields that go into the rule in formal.json (plan.md section 6 has the
    table). The status is "accepted", "ambiguous" or "rejected". The chosen translation
    (reading, antecedent, consequent) is the most common one, or the one a vote picked
    ("voted": "7/8"). When the translations disagree, "alternative" is the second most
    common one and "differs_when" a situation where the two differ.
    """
    clusters = _group_by_meaning(vocab, answers)
    if not clusters:  # not a single usable translation
        return {"status": "rejected", "clusters": [], "entropy": 0.0}

    clusters.sort(key=len, reverse=True)
    sizes = [len(cluster) for cluster in clusters]
    # Shannon entropy of the cluster sizes: 0 when all samples agree, larger the
    # more evenly they're spread over more readings.
    entropy = -sum(n / sum(sizes) * math.log(n / sum(sizes)) for n in sizes)
    if entropy <= LOW_ENTROPY:
        status = "accepted"
    elif entropy <= HIGH_ENTROPY:
        status = "ambiguous"
    else:
        status = "rejected"

    best_answer, best_rule = _simplest(clusters[0])
    # Translations that don't agree, but differ only in which symbols they use,
    # vote: the rule is accepted with what more than half of them entail.
    voted = _try_symbol_vote(vocab, clusters) if status != "accepted" else None
    if voted:
        best_answer, best_rule = _simplest(clusters[voted[0]])
        status = "accepted"
    # abs() only turns the float "-0.0" of a single cluster into "0.0".
    result = {"status": status, "clusters": sizes, "entropy": abs(round(entropy, 3)), **best_answer}
    if voted:  # how many of the usable translations entail the chosen one
        result["voted"] = f"{voted[1]}/{sum(sizes)}"
    if status != "accepted":
        other_answer, other_rule = _simplest(clusters[1])
        result["alternative"] = other_answer
        result["differs_when"] = vocab.difference(best_rule, other_rule)
    # Reject a consequent that's always true: it demands nothing, even if all
    # the translations agree.
    if vocab.impossible([z3.Not(best_rule.consequent)]):
        result["status"], result["empty"] = "rejected", True
    elif not vocab.impossible([best_rule.antecedent]) and vocab.impossible([best_rule.antecedent, best_rule.consequent]):
        # The rule can apply and can never be obeyed. Usually a symbol is missing:
        # "WHEN a refund is paid THEN the order was delivered before the run", with no
        # symbol for "was delivered before", becomes `refund_paid => false`, which
        # clashes with every rule that makes its condition true. The rule is read
        # again (_read_again), but its status stays: "WHEN a refund is paid THEN it is
        # never paid twice" is rightly `refund_paid_twice => false`.
        result["never_obeyed"] = True
    if result["status"] != "accepted":
        # How many translations demand nothing: the rule lacks a symbol for its
        # demand, and is read again (_read_again).
        nothing = sum(vocab.impossible([z3.Not(rule.consequent)]) for cluster in clusters for _, rule in cluster)
        if nothing:
            result["demand_nothing"] = nothing
    return result


def _group_by_meaning(vocab: Vocabulary, answers: list[dict], allowed=None) -> list[list[tuple[dict, Rule]]]:
    """Return the translations in groups that mean the same; steps 3 and 5 both count them this way.

    Each group is a list of (answer, compiled rule), in the order the answers came. An
    answer that can't be compiled (an unknown symbol, a malformed formula, "none")
    doesn't count.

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
    """Choose a translation that more than half of the usable answers imply.

    An answer supports a candidate if obeying the answer also obeys the candidate:

        3 x  move_succeeds => message_shown
        2 x  move_succeeds => (and message_shown summary_shown)

    All five support the first translation; only two support the second. Return
    (cluster index, support), or None if no candidate has a majority, or if the same
    symbols express two meanings (count = 5 versus count >= 5): that's a second
    reading of the words, and the rule stays ambiguous.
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
        if more_than_half(support_count, total_samples):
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
    """Return the translation of a cluster with the shortest formulas; they all mean the same anyway."""
    return min(cluster, key=lambda pair: len(pair[0]["antecedent"]) + len(pair[0]["consequent"]))


# ---------------------------------------------------------- step 4: facts vote


def _fact_formula(vocab: Vocabulary, text: str, repair: bool = True) -> tuple[str, z3.BoolRef]:
    """Return a sampled fact's formula as text and in Z3; raise ValueError if it's unusable.

    The most common slip, in 3.4% of all sampled facts, is a formula without its outer
    parentheses: ">= count 0" for "(>= count 0)". With `repair` it gets them back.
    Other slips, like an operator "!=" or a name that isn't a symbol, aren't repaired.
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
    """Keep the facts that most of the sampled answers agree on.

    answers  the LLM's answers, each {"facts": [{"text": ..., "formula": ...}]}
    asked    how many answers were requested (some may have come back unusable)
    repair   give a formula its missing outer parentheses (_fact_formula); False
             only to measure what the repair changes

    Two answers rarely word a fact the same way, so logic decides: an answer agrees
    with a fact when the fact follows from that answer's own facts. So "a and b
    exclude each other" agrees with "a implies not b". Return the "background" list
    of formal.json: {"id": "F1", "text": ..., "formula": ..., "support": "7/8"}.
    """
    # Each answer becomes the list of its usable facts, as (fact dict, Z3 formula).
    usable: list[list[tuple[dict, z3.BoolRef]]] = []
    for answer in answers:
        facts = []
        for fact in answer["facts"]:
            try:
                text, formula = _fact_formula(vocab, fact["formula"], repair)
            except ValueError:
                continue  # unknown symbol or malformed formula: this fact doesn't count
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
        if not more_than_half(agreeing, asked):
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
    """Pick the rules that step 5 translates again, and the symbols to hide from each.

    A rule qualifies when its consequent uses a symbol that no other rule uses. Such a
    private symbol hides meaning from the solver: "the record is removed", as a symbol
    of its own, can't clash with "the record is retained", whatever the words say.
    Return {rule id: names to hide} for the rules that qualify.
    """
    compiled = {rule["id"]: vocab.rule(rule) for rule in formal_rules if rule["status"] != "rejected"}
    hide = {}
    for rule_id, rule in compiled.items():
        others = [other for other_id, other in compiled.items() if other_id != rule_id]
        used_elsewhere = set().union(*(vocab.symbols_in(other.formula) for other in others))
        other_outcomes = set().union(*(vocab.symbols_in(other.consequent) for other in others))
        private = vocab.symbols_in(rule.consequent) - used_elsewhere
        if private and other_outcomes:
            # The model may use only the symbols of the rule's own antecedent and the
            # outcomes of the OTHER rules: outcomes are linked to outcomes only. Shown
            # everything, it also "explains" an outcome by another rule's event ("the
            # system prompts for confirmation" becomes "the owner confirms").
            visible = vocab.symbols_in(rule.antecedent) | other_outcomes
            hide[rule_id] = set(vocab.variables) - visible
    return hide


def _links(vocab: Vocabulary, rules: list[dict], hidden: dict[str, set[str]],
           answers_per_rule: list[list[dict]], asked: int, facts: list[dict]) -> list[dict]:
    """Turn the second translations of step 5 into assumed facts ("links").

    When more than half of a rule's `asked` answers agree on one meaning, written with
    the symbols it was shown (`hidden` lists the others), that meaning is linked to it:

        rule            confirmed => record_removed          (private symbol)
        agreed answer   confirmed => (not record_retained)
        link            (confirmed and record_removed) => (not record_retained)

    An answer of "none" (the other symbols can't express the rule) counts against a
    link. Like any assumed fact, a link can add a conflict or make one doubtful, and a
    conflict that needs it says so. `facts` are those kept in step 4.
    """
    kept = [vocab.parse(fact["formula"]) for fact in facts]
    links = []
    for rule, answers in zip(rules, answers_per_rule):
        # An answer that uses a symbol it wasn't shown doesn't count.
        clusters = _group_by_meaning(vocab, answers, allowed=lambda candidate: not (
            vocab.symbols_in(candidate.formula) & hidden[rule["id"]]))
        if not clusters:
            continue
        best = max(clusters, key=len)
        if not more_than_half(len(best), asked):
            continue  # no majority for one meaning
        answer, _ = _simplest(best)
        formula_text = f"(=> (and {answer['antecedent']} {rule['consequent']}) {answer['consequent']})"
        formula = vocab.parse(formula_text)
        # A link is kept even when the voted facts already imply it: probe.ask_about_each_rule
        # may take one of those facts out, and the link mustn't go with it.
        if vocab.impossible(kept + [formula]):
            continue  # contradicts the facts kept so far
        kept.append(formula)
        links.append({
            "id": f"F{len(facts) + len(links) + 1}",
            "text": f"What {rule['id']} demands, in the terms of the other requirements: {answer['reading']}",
            "formula": formula_text,
            "support": f"{len(best)}/{asked}",
            "restates": rule["id"],
            # The agreed restatement itself; probe.ask_about_each_rule checks the link with it.
            "antecedent": answer["antecedent"],
            "consequent": answer["consequent"],
        })
    return links
