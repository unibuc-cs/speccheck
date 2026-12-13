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
   change, is taken). Each name of that list is then asked about on its
   own: do the words of the change say that the code of this name changes,
   or only what happens from now on? "With this change the pumps open the
   lower gate themselves", in a change that opens no tool to another role,
   says what the pumps do. A name stays if most of 8 answers say that its
   code changes, and at least half of those say what the change does to the
   code: what the name gets (`publish_page`, for an agent that gets that
   tool), a new number for a limit, or the part of the code that is edited,
   in words of the change ("`agents/seo.yaml`", "its definition"). "The
   keeper now closes the gate behind the last boat itself", and not a word
   about the code: the answers say that the keeper's code changes and name
   no part of it, and the keeper is not altered. What the change alters is
   not held against it. Of a name that gets things, that is those things:
   an agent that gets one tool and is made to call another, which it does
   not have, is a finding. Of a name that gets nothing by name, the model
   is asked about each tool of the code that a rule needs from it: does the
   change name this tool and give it to the name? "(the hand-over)" next
   to the file of an agent does not give it the tool that delegates. Our
   code lists the names that are new with the change: what its text writes
   as code and the catalog does not have (`archive_page`, where the code
   has no tool of that name). Somebody who lacks a new thing lacks nothing
   that the code has, so that is not held against the change either.
2. For each rule the model names the entries of the catalog that the rule
   is about (8 answers; a name that a quarter of them give is taken).
3. The model is given those names, their connections and the facts about
   them. It says what has to happen for the rule to be obeyed, thing by
   thing, and of each what the code says of it. For a thing that the code
   makes impossible it gives the names of the code that do so and the
   symbol of the rule that says the thing happens, and that gives a
   formula: the symbol is never true. A thing that rests on a name of step
   1 is left out (8 answers; a formula that most of them agree on is kept,
   as for the assumed facts). So is a thing that somebody has no means for,
   where the rule does not name them and another has the means: "the links
   are rewritten", in a workflow of three agents, is not held against the
   one of them that cannot rewrite links.
4. Where a name of the rule is a limit with a number (12 steps for an agent
   in one turn), the model says how many of what the limit counts the rule
   takes when it is obeyed, as an expression: (+ 1 n) for one check and one
   call for each of n images. It does not compare. The fact is "if the rule
   is obeyed, that number is at most 12", with the 12 of the catalog, or
   with the number that the change gives the limit ("raised from 12 to
   16": 16; 8 answers, agreed on as in step 3). The model also says
   whether work is
   passed to the agent once or several times in the run; the count of an
   agent that is given work several times is held against its limit only
   where the code says that the limit is for all the times together. A
   thing that the model itself calls over such a limit is left out: our
   code does that comparing.
5. The solver asks: is there a situation that the code allows in which the
   rule applies? Can the rule be obeyed in one? If it applies and cannot be
   obeyed, that is a finding: the rule demands what the code does not allow.
   A rule that leaves a number open ("for any n from 1 to 20") is also
   tried with the number at the two ends of what its condition allows: with
   5 images it can be obeyed, and with 20 it cannot.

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
from .logic import SOLVER_TIMEOUT_MS, Vocabulary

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
# What can name a part of the code that a change edits: the name of a file, or one of the parts that the
# question about a listed name gives (CHANGES_SYSTEM). Words that only say who does what are no such part:
# "the insights agent" was taken for the part of the code that a change edits, of a change that says
# nothing of the code (experiments.md 9.35).
FILE_NAME = re.compile(r"[\w.-]+\.(?:py|ya?ml|md|toml|json|txt|cfg|ini)\b|[\w.-]+/[\w./-]+")
CODE_PARTS = re.compile(r"\b(?:definitions?|tools|tables?|settings?|marks?|marked)\b", re.IGNORECASE)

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

# One question about all names gives a list that is too long with one of the
# two models. Qwen3.8 listed a name in 59 of 145 runs of eval36 where Qwen4
# listed one in 17, mostly from a sentence about what somebody does ("the
# insights agent reads the page"), and a rule about a listed name is not held
# against the code: 20 of 30 planted demands were missed that way (T84). So
# each listed name is asked about again, alone, with the three things that a
# sentence about it can be.
CHANGES_SYSTEM = """\
You are given what a change to a software system says of itself, and one \
name that the code of the system declares. The change was read as altering \
that name, and the words that were taken for it are quoted.

Say what the change says about the code of this name:
- says: one of
  "the code changes": the change says that the code is changed for this \
name: its definition is edited, it gets or loses a tool, a skill or a right, \
the code behind it is changed, or it gets another value.
  "what happens": the change says what this one does, or what happens, once \
the change is made. It does not say that the code of this name is changed \
for it.
  "stays as it is": the change says that this name, or everything of its \
kind, stays as it is.
- words: the words of the change that say so, copied exactly.
- edited: only for "the code changes": the part of the code that the change \
says is edited for this name, in the change's own words, copied exactly: a \
file, a definition, a list of tools, a table, a setting, a mark, or the name \
of the tool or the right that is given. Empty if the change names no part \
of the code for this name.
- gets: only for "the code changes", and only if the name gets something: \
the names of the tools, skills or rights that it gets, exactly as the \
change writes them. Otherwise empty.
- value: only for a setting or a limit that gets another value: the new \
value, as the change writes it. Otherwise empty.

A change often says first what somebody does from now on, and then what it \
changes in the code, or that it changes nothing there. What it says about \
the code decides. A sentence about what somebody does is no word about \
their code."""
CHANGES_SCHEMA = {
    "type": "object",
    "properties": {"says": {"type": "string", "enum": ["the code changes", "what happens", "stays as it is"]},
                   "words": {"type": "string"}, "edited": {"type": "string"},
                   "gets": {"type": "array", "items": {"type": "string"}}, "value": {"type": "string"}},
    "required": ["says", "words", "edited", "gets", "value"],
    "additionalProperties": False,
}

# A name that the change alters and that gets nothing by name ("the file of
# the agent (the hand-over)") had every demand about it set aside, also the
# demand of a tool that the change does not give (experiments.md 9.33). So
# where a rule needs a tool of the code from such a name, the model is asked
# about that tool alone. A tool is given only where the change writes its
# name: the real project's change that cannot be built lists the file of an
# agent with "(the hand-over)", and its authors count that hand-over among
# the reasons, because only the orchestrator has the tool that delegates.
# Asked whether words like these give the tool, the model said no in 8
# answers of 8, also for a change that was reworded to mean it; so a "yes"
# without the name would be ours, not the model's, and it is not taken.
GIVES_SYSTEM = """\
You are given what a change to a software system says of itself, one name \
that the code of the system declares and whose code the change changes, and \
one thing of the code that this name does not have as the code is now.

Does the change say that the name gets this thing?
- gives: "yes" if the change names this thing and says that the name gets \
it: it is added to the name's definition or list, opened to it, or given to \
it. "no" if the change does not name the thing, gives the name something \
else, changes its code for another reason, or only says what the name does \
from now on.
- words: for "yes", the words of the change that say so, copied exactly. \
Otherwise empty."""
GIVES_SCHEMA = {
    "type": "object",
    "properties": {"gives": {"type": "string", "enum": ["yes", "no"]}, "words": {"type": "string"}},
    "required": ["gives", "words"],
    "additionalProperties": False,
}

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

# The model is not asked whether a limit is kept. Asked that, in the question
# above, it saw "one call for each image, up to 20" go over 12 steps in 1 run
# of 5, and once took 38 steps for more than 40 (E49). It is asked for the
# number that the limit counts, and our code compares.
LIMITS_SYSTEM = """\
You are given one requirement of a change to a software system, the symbols \
that its formula is written in, and what the code of the system says: the \
names that it declares, how they are connected, and facts from its comments.

Some of the names are limits: the code allows at most that many of \
something. Think of a run of the system in which the requirement applies \
and is obeyed in full. For each limit, and for each one whose count it \
limits in that run, give one entry:
- limit: the name of the limit.
- of: whose count it is, or the count of what. For a limit on what several \
do together, all of them together.
- given_work: "once" if the one of `of` gets the request, or one piece of \
work, and does all of its part in one go, however many things it does in \
it. "several times" if work is passed to it again and again in that run, \
each time a piece of its own, such as once for each of several things. \
For all together: "once".
- holds_for: what the code says that the limit holds for. "each time" if \
the code says that the count starts again every time the one is given \
work; "all together" if the code says that the count runs over the whole \
run; "not said" if the code says neither.
- counted: what the requirement makes happen in the whole run that this \
limit counts, thing by thing, each with how many times. Go by what the \
code says is counted, also where that is no call of a tool.
- number: their sum, as an SMT-LIB integer expression in prefix notation, \
with whole numbers and the symbols of the list, written exactly as the list \
names them: (+ 2 (* 3 crate_count)) for two things once and three for each \
crate, where the list has a symbol crate_count. A letter by which the \
requirement names a number is not a symbol: write the symbol of the list \
that stands for that number, and put no value in its place.

Count what the requirement says has to happen, and what the code says must \
come with it. Do not count what would only be sensible. Leave out a limit \
that counts nothing of what the requirement demands.

You do not compare the number with the limit: a program does that \
afterwards. So give an entry also when the number is small."""


def _limits_schema(limits: list[str]) -> dict:
    """The schema of an answer about the limits of one rule."""
    return {
        "type": "object",
        "properties": {"limits": {"type": "array", "items": {
            "type": "object",
            "properties": {"limit": {"type": "string", "enum": limits}, "of": {"type": "string"},
                           "given_work": {"type": "string", "enum": ["once", "several times"]},
                           "holds_for": {"type": "string", "enum": ["each time", "all together", "not said"]},
                           "counted": {"type": "string"}, "number": {"type": "string"}},
            "required": ["limit", "of", "given_work", "holds_for", "counted", "number"],
            "additionalProperties": False}}},
        "required": ["limits"],
        "additionalProperties": False,
    }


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


def capabilities(change_dir: Path) -> set[str]:
    """The names of the capabilities of a change: the folders of its specs. They name specs, and no code."""
    return {path.name for path in (change_dir / "specs").glob("*") if path.is_dir()}


def new_names(change_dir: Path, catalog: dict) -> set[str]:
    """The names that are new with a change: its text writes them as code, and the catalog does not have them.

    "Written as code" is a word between backticks, or a word with an
    underscore in it: `archive_page`, `translation.max_open_jobs`,
    pin_asset. The whole text of the change is read, its rules too: a tool
    can be named nowhere but in the rule that uses it. The names of files
    and of the change's own capabilities are left out.
    """
    text = "\n".join(path.read_text(encoding="utf-8") for path in sorted(change_dir.rglob("*.md")))
    known = {entry["name"] for entry in catalog["names"]} | capabilities(change_dir)
    written = re.findall(r"`([^`\s]+)`", text) + re.findall(r"(?<![\w./`-])[A-Za-z][A-Za-z0-9]*(?:_[A-Za-z0-9]+)+(?![\w/-])", text)
    names = set()
    for word in written:
        word = word.strip(".,;:()")  # `bulk_size_ok()`, and a name at the end of a sentence
        if (len(word) > 2 and re.fullmatch(r"[A-Za-z][\w.-]*", word)
                and not re.search(r"\.(py|md|json|ya?ml|toml|txt)$", word) and word not in known):
            names.add(word)
    return names


def _named(text: str, names) -> set[str]:
    """The names of `names` that `text` holds as whole words."""
    return {name for name in names if re.search(rf"(?<![\w.-]){re.escape(name)}(?![\w-])", text)}


def _comes_with_the_change(need: dict, new: set[str], known: set[str]) -> bool:
    """Is the one who lacks a means, or the means, new with the change?

        who "the publishing agent", by "archive_page", and the code has no
        tool `archive_page`: the change brings the tool, and whose tool it
        is, is the change's to say.

    It is, if the answer names a new thing there and nothing that the code
    has. Where the answer has no name for the means, what has to be done is
    looked at in the same way, for the new names that look like code. A
    demand of a thing that the code has stays: "the translation agent calls
    `set_page_metadata`", which exists and which that agent does not have,
    also in a change that brings another tool.
    """
    who, means = _named(need["who"], known), _named(need["by"], known) - _named(need["who"], known)
    if _named(need["who"], new) and not who:
        return True
    if _named(need["by"], new):
        return not means
    like_code = {name for name in new if "_" in name or "." in name}
    return not means and bool(_named(need["does"], like_code)) and not _named(need["does"], known)


def _entry(entry: dict, value: bool = False, raised: dict[str, int] | None = None) -> str:
    """One name of the catalog as a prompt shows it. `raised`: the limits that the change gives a new number."""
    now = (raised or {}).get(entry["name"])
    number = f", value {now} with the change ({entry['value']} before it)" if now is not None else f", value {entry.get('value')}"
    return (f"- {entry['name']} ({entry['kind']}{', ' + entry['is'] if entry.get('is') else ''})"
            + (number if value and "value" in entry else "")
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


def _written_as_code(text: str, says: str, specs: set[str]) -> bool:
    """Does `text` hold the name of a file, or a word that the change writes as code (between backticks)?

    The change's own capabilities are no code: `fs-0604-rewrite-with-numbers`.
    """
    text = text.replace("`", "")
    if FILE_NAME.search(text):
        return True
    written = {word for word in re.findall(r"`([^`\s]+)`", says) if word not in specs and len(word) > 2}
    return bool(_named(text, written))


def _names_a_part(words: str, name: str, says: str, specs: set[str], quoted: str = "") -> bool:
    """Do `words`, which an answer gives as the part of the code that is edited for `name`, name such a part?

        "`agents/seo.yaml`", "its definition", "list of tools": yes, if the
        change has these words
        "", "the keeper", "`quick-lookup`" (the capability that the change
        adds): no
        "the insights agent", "The keeper now closes the gate behind the
        last boat itself": no. They are words of the change, and say who
        does what, not which part of the code is edited.

    The words have to hold the name of a file, a word that the change writes
    as code, or one of the parts that the question lists (a definition, a
    list of tools, a table, a setting, a mark). Or the words that the answer
    quotes for the change ("The `routing` skill gains one sentence", with
    the edited part "one sentence") hold a file or a word written as code.
    The name itself is such a part only where the change writes it as code:
    "`list_loans` gains the number of days" is about the code of that tool.
    """
    plain_words, text = plain(words.replace("`", "")), plain(says.replace("`", ""))
    if not plain_words or plain_words not in text or any(spec in plain_words for spec in specs):
        return False
    if plain_words.lower() in (name.lower(), f"the {name.lower()}") and f"`{name}`" not in says:
        return False
    return (_written_as_code(words, says, specs) or bool(CODE_PARTS.search(words))
            or _written_as_code(quoted, says, specs))


def confirmed(llm: LLM, says: str, catalog: dict, listed: list[dict], new: set[str] = frozenset(),
              samples: int = 8, temperature: float = 0.7, specs: set[str] = frozenset()) -> tuple[list[dict], list[dict]]:
    """The names of `listed` whose code the change says it changes, and the other names of it. LLM.

        "With this change the pumps open the lower gate themselves", and
        further down "no tool is opened to another role": the pumps were
        listed, and the change does not say that their code changes.

        "The keeper now closes the gate behind the last boat itself", and
        not a word about the code. Asked, the model says that the keeper's
        code changes; asked which part of the code, it has none to name.

    listed  what `altered` gives
    new     the names that are new with the change (`new_names`)
    specs   the names of the change's capabilities (`capabilities`)

    Each name is asked about on its own (CHANGES_SYSTEM). It stays if most
    of the answers say that its code changes, and at least half of those
    say what the change does to the code: they name something that it gets,
    a new number for it, or the part of the code that is edited, in words
    of the change (`_names_a_part`). Its entry then has "code", how many
    said that the code changes, "gets": the names of the catalog, and the
    new names, that at least half of those answers say it gets, and for a
    limit of the catalog "value": the whole number that at least half of
    them give as its new value.
    """
    names = {entry["name"] for entry in catalog["names"]} | set(new)
    limits = {entry["name"] for entry in catalog["names"]
              if isinstance(entry.get("value"), int) and not isinstance(entry.get("value"), bool)}

    def ask(entry: dict) -> list[dict]:
        about = "\n".join(_entry(one) for one in catalog["names"] if one["name"] == entry["name"])
        user = (f"The name:\n{about}\n\nThe words that were taken for the change altering it:\n"
                f"\"{entry['quote']}\"\n\nWhat the change says of itself:\n{says}")
        return llm.ask(CHANGES_SYSTEM, user, CHANGES_SCHEMA, samples=samples, temperature=temperature)

    with ThreadPoolExecutor(max_workers=8) as pool:  # LLM calls only
        asked = list(pool.map(ask, listed))
    kept, others = [], []
    for entry, answers in zip(listed, asked):
        name = entry["name"]
        yes = [answer for answer in answers if answer["says"] == "the code changes"]
        got = [[one for one in _named(" ".join(answer["gets"]), names - {name})] for answer in yes]
        numbers = [re.fullmatch(r"`?(-?\d+)`?", answer.get("value", "").strip()) for answer in yes]
        numbers = [int(number.group(1)) if number and name in limits else None for number in numbers]
        said_how = sum(bool(gets) or number is not None
                       or _names_a_part(answer.get("edited", ""), name, says, set(specs), answer.get("words", ""))
                       for answer, gets, number in zip(yes, got, numbers))
        entry = {**entry, "code": f"{len(yes)}/{samples}"}
        if 2 * len(yes) <= samples or 2 * said_how < len(yes):
            others.append(entry)
            continue
        got = [one for gets in got for one in gets]
        entry["gets"] = sorted(one for one in set(got) if 2 * got.count(one) >= len(yes))
        for number in set(numbers) - {None}:
            if 2 * numbers.count(number) >= len(yes):
                entry["value"] = number
        kept.append(entry)
    return kept, others


def gives(llm: LLM, says: str, catalog: dict, pairs: list[tuple[str, str]],
          samples: int = 8, temperature: float = 0.7) -> dict[str, dict[str, str]]:
    """For each (name, thing) of `pairs`: does the change say that the name gets the thing? LLM.

        the change lists "`agents/seo.yaml` (the hand-over)", and a rule has
        the seo agent call `update_page_content`: the seo agent's code
        changes, and not for that tool.

    Returns name -> {thing: "6/8"}: how many answers say yes, with words
    that are in the change and that name the thing. The name gets the thing
    if most do.
    """
    entries = {entry["name"]: entry for entry in catalog["names"]}
    text = plain(says)

    def ask(pair: tuple[str, str]) -> int:
        name, thing = pair
        user = (f"The name:\n{_entry(entries[name])}\n\nThe thing that it does not have:\n{_entry(entries[thing])}\n\n"
                f"What the change says of itself:\n{says}")
        answers = llm.ask(GIVES_SYSTEM, user, GIVES_SCHEMA, samples=samples, temperature=temperature)
        return sum(answer["gives"] == "yes" and plain(answer["words"]) in text and bool(_named(answer["words"], {thing}))
                   for answer in answers)

    with ThreadPoolExecutor(max_workers=8) as pool:  # LLM calls only
        counts = list(pool.map(ask, pairs))
    told: dict[str, dict[str, str]] = {}
    for (name, thing), count in zip(pairs, counts):
        told.setdefault(name, {})[thing] = f"{count}/{samples}"
    return told


def knowledge(catalog: dict, names: set[str], raised: dict[str, int] | None = None) -> str:
    """What the catalog says about `names`: the entries, their connections in full, and the facts about them.

    raised  the limits that the change gives a new number: name -> number. They are shown with it.
    """
    lines = ["Names:"] + [_entry(entry, True, raised) for entry in catalog["names"] if entry["name"] in names]
    # A connection is shown from both ends, each time with all that is tied
    # there: "has no other tool" is what most findings rest on.
    outgoing: dict[tuple, list[str]] = {}
    incoming: dict[tuple, list[str]] = {}
    for connection in catalog["connections"]:
        outgoing.setdefault((connection["from"], connection["link"]), []).append(connection["to"])
        incoming.setdefault((connection["link"], connection["to"]), []).append(connection["from"])
    tied = [f"- {source} {link}: {', '.join(targets)} (these and no others)"
            for (source, link), targets in outgoing.items() if source in names]
    # Where work passes between names of one kind (an assistant hands work over to another), one of that
    # kind that passes nothing on is shown so: "care hands work over to: none". Without that line the model
    # read "hands work over to catalogue: only front" and still said that the code allows the care assistant
    # to hand a sheet over to the catalogue assistant, in 4 to 7 answers of 8 (experiments.md 9.38).
    kinds: dict[str, set[str]] = {}
    for entry in catalog["names"]:
        kinds.setdefault(entry["name"], set()).add(entry["kind"])
    links: dict[str, list[set[str]]] = {}
    for connection in catalog["connections"]:
        links.setdefault(connection["link"], []).append(kinds.get(connection["from"], set())
                                                        & kinds.get(connection["to"], set()))
    peers = {link: set.union(*shared) for link, shared in links.items() if all(shared)}
    tied += [f"- {name} {link}: none" for link, kind in peers.items() for name in sorted(names)
             if kinds.get(name, set()) & kind and (name, link) not in outgoing]
    tied += [f"- {link} {target}: only {', '.join(sources)}"
             for (link, target), sources in incoming.items() if target in names]
    if tied:
        lines += ["", "Connections:"] + tied
    # A fact that a developer struck stays in the file and is not used (catalog.py).
    facts = [fact for fact in catalog["facts"] if names & set(fact["about"]) and fact.get("status") != "struck"]
    if facts:
        lines += ["", "Facts from the comments of the code:"]
        lines += [f"- {fact['id']} ({fact.get('source', 'said by the team')}): {fact['text']}" for fact in facts]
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


def _means(need: dict, known: set[str]) -> set[str]:
    """The names of the code that an answer gives as the means for a thing; the one who does it is none of them."""
    return _named(need["by"], known) - _named(need["who"], known)


def _is_yes(support: str) -> bool:
    """ "6/8": most of the answers said yes."""
    yes, of = map(int, support.split("/"))
    return 2 * yes > of


def _covered(need: dict, got: set[str], changes: set[str], known: set[str], told: dict[str, str] | None = None) -> bool:
    """Is a thing that somebody has no means for covered by what the change does to a name of it?

        the change gives the translation agent `count_words`, and a rule
        has that agent call `set_page_metadata`, which the code has and
        which the agent does not have: not covered, the demand stays.

    got   what the change says that the name gets, by name
    told  for the things of the code that the model was asked about, for
          this name: does the change say that the name gets them (`gives`)

    The thing is covered if the answer names no means of the code for it
    (it cannot be said what is lacking), or a means that the change gives
    to the name or alters. Where the name gets things by name, no other
    means is covered. Where it gets nothing by name, a means is covered
    unless the model was asked about it and said that the change does not
    give it.
    """
    told = told or {}
    means = _means(need, known)
    if not means or means & (got | changes | {thing for thing, support in told.items() if _is_yes(support)}):
        return True
    return not got and not any(thing in told for thing in means)


def _names_nobody(need: dict, text: str, holders: dict[str, set[str]]) -> bool:
    """Does the rule leave open who does a thing, while somebody in the code has the means for it?

        "THEN the links are rewritten, nothing is republished, and p7 stays
         published", in a workflow of three agents. The answer: "publishing
         cannot rewrite the links (no means for it)". The rule does not say
         that publishing rewrites them, and the authoring agent can.

    text     the text of the rule
    holders  thing of the code -> the ones that have it (the connections of the catalog)

    Yes, if what the rule demands names none of those that the answer says
    lack the means, and one of the means that the answer names is held by
    another. What a rule demands is its text after THEN: a name in its
    condition says who is asked, or what came before, and not who does the
    thing. "WHEN the keeper is asked to close the lock for the night [...]
    THEN the chamber is drained": the keeper has no means to drain it, the
    pumps have, and the keeper passes them the work.
    """
    actors = set().union(*holders.values()) if holders else set()
    lacking = _named(need["who"], actors) or set(need["rests_on"]) & actors
    means = (set(need["rests_on"]) | _named(need["by"], set(holders))) - lacking
    demands = text.split(" THEN ", 1)[-1]  # a text without THEN is read whole
    named = any(re.search(rf"(?<![\w.-]){re.escape(name)}(?![\w-])", demands, re.IGNORECASE) for name in lacking)
    return not named and any(holders.get(thing, set()) - lacking for thing in means)


def _facts_of(vocab: Vocabulary, answer: dict, changes: set[str], agents: set[str],
              new: set[str] = frozenset(), known: set[str] = frozenset(), counted: set[str] = frozenset(),
              gets: dict[str, set[str]] | None = None, told: dict[str, dict[str, str]] | None = None,
              text: str = "", holders: dict[str, set[str]] | None = None) -> dict:
    """The facts in logic that one answer gives: one for each thing that the code makes impossible.

    changes  the names that the change alters. A thing is left out if it
             rests on one of them. Somebody who has no means for a thing is
             also left out if the change alters them or the means. But a
             tool that refuses, or a limit, stays whoever meets it: that the
             change gives an agent a new tool does not open a guard.
    gets     for a name that the change alters, the things that the change
             says it gets. Somebody who gets things and has no means for
             another thing is not left out (_covered)
    told     for a name that the change alters and that gets nothing by
             name, what the model said of the things that rules need from
             it (`gives`)
    text     the text of the rule, and
    holders  who has what in the code: somebody who has no means for a
             thing is left out if the rule does not say that they do it and
             another has the means (_names_nobody)
    agents   the names of the catalog that are agents
    new      the names that are new with the change (new_names). Somebody
             who has no means for a thing is left out if they, or the means,
             are new (_comes_with_the_change)
    known    all names of the catalog
    counted  the limits of the catalog that have a number. A thing that the
             model calls over such a limit is left out: the comparing is
             done from the counts (_counts_of)

    The formula of the entry is taken if it can be read. If not, and the
    entry names a yes/no symbol, the fact is that the symbol is never true.
    """
    facts, gets, told = [], gets or {}, told or {}
    for need in answer["needs"]:
        if need["code"] not in IMPOSSIBLE:
            continue
        if need["code"] == "no means for it":
            actors = f"{need['who']} {need['by']}"
            touched = [name for name in changes if name in need["rests_on"] or _named(actors, {name})]
            if any(_covered(need, set(gets.get(name, ())), changes, set(known), told.get(name)) for name in touched):
                continue
            if new and _comes_with_the_change(need, set(new), set(known)):
                continue
            if holders and _names_nobody(need, text, holders):
                continue
        elif need["code"] == "limit too low" and set(counted) & set(need["rests_on"]):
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


def _counts_of(vocab: Vocabulary, rule: dict, answer: dict, values: dict[str, int],
               raised: set[str] = frozenset()) -> dict:
    """The facts in logic that one answer about the limits gives: one for each count.

        limit "runtime.max_tool_calls" (12 in the catalog), number "(+ 1 n)"
        ->  (=> (and <the rule's condition> <what it demands>) (<= (+ 1 n) 12))

    The number is what the rule takes when it is obeyed, so the fact says:
    if the rule applies and is obeyed, the number is within the limit. A
    number that cannot be read gives no fact. For a limit of `raised` the
    number of `values` is the one that the change gives it, and the fact
    says so.

    An agent that is given work nine times and makes three calls each time
    makes 27 in the run. The 27 are held against its limit only if the code
    says that the limit is for all the times together. Where the code says
    "each time", or does not say, the entry is left out: what the code does
    not say is not held against a change.
    """
    facts = []
    for entry in answer["limits"]:
        if entry["given_work"] == "several times" and entry["holds_for"] != "all together":
            continue
        number, most = entry["number"].strip(), values.get(entry["limit"])
        if " " in number and not number.startswith("("):
            number = f"({number})"  # "+ 2 n": the outer parentheses are missing, as in formalize._fact_formula
        formula = f"(=> (and {rule.get('antecedent', 'true')} {rule['consequent']}) (<= {number} {most}))"
        try:
            vocab.parse(formula)
        except ValueError:
            continue
        with_the_change = " with the change" if entry["limit"] in raised else ""
        facts.append({"text": f"{entry['limit']} is {most}{with_the_change}, and the requirement takes {number} of it "
                              f"({entry['of']}: {entry['counted']})",
                      "formula": formula, "rests_on": [entry["limit"]]})
    return {"facts": facts}


def _end_against(vocab: Vocabulary, compiled, formulas: list) -> dict | None:
    """A number that the rule's condition leaves open, at an end of its range where the rule cannot be obeyed.

        "WHEN a request names n images, for any n from 1 to 20 THEN the
         optimizer makes one call for each image AND ends with an answer"

    With 5 images the rule can be obeyed, so the question "can it be obeyed
    in a situation that the code allows" says yes. With 20 it cannot, and
    that is a situation in which it applies as well. So for each whole
    number in the condition, Z3 is asked for the largest and for the
    smallest value that the condition and the code leave it, and the rule
    is tried with the number held there. Only the two ends: counts grow with
    the number (as in checks._Screen.end_that_clashes, for contradictions).

    Returns {"symbol": "n", "value": 20, "end": "largest"} or None.
    """
    for name in sorted(vocab.symbols_in(compiled.antecedent)):
        number = vocab.variables[name]
        if not z3.is_int(number):
            continue
        for end in ("largest", "smallest"):
            search = z3.Optimize(ctx=vocab.ctx)
            search.set("timeout", SOLVER_TIMEOUT_MS)
            search.add(compiled.antecedent, *formulas)
            goal = search.maximize(number) if end == "largest" else search.minimize(number)
            if search.check() != z3.sat:
                return None
            value = search.upper(goal) if end == "largest" else search.lower(goal)
            if not z3.is_int_value(value):
                continue  # no end on this side
            if vocab.impossible([compiled.antecedent, compiled.consequent, number == value] + formulas):
                return {"symbol": name, "value": value.as_long(), "end": end}
    return None


def _unsure(vocab: Vocabulary, rule: dict, counts: list[dict], values: dict[str, int], raised: set[str],
            facts: list[dict]) -> list[str]:
    """The limits that some of the answers count, too few for a count to be kept, where with that count and
    the facts that were kept the rule cannot be obeyed. Z3.

        "WHEN 2 boats go up one after another, each in a locking of its own
         THEN the pumps make 2 successful calls of fill_chamber and 2 of
         drain_chamber": the 8 answers count the calls against the caps of
         the two tools, 2 each, and 3 of them also against the pumps' 3
         moves, 4. Three is not most of 8, and with their count the rule
         cannot be obeyed: the question is asked once more, with the pumps'
         moves named above all.
    """
    compiled = vocab.rule(rule)
    kept = [vocab.parse(fact["formula"]) for fact in facts]
    named = {limit for fact in facts for limit in fact.get("rests_on", [])}
    counted: dict[str, set[str]] = {}
    for answer in counts:
        for fact in _counts_of(vocab, rule, answer, values, raised)["facts"]:
            counted.setdefault(fact["rests_on"][0], set()).add(fact["formula"])
    unsure = []
    for limit, formulas in sorted(counted.items()):
        if limit in named:
            continue
        for formula in sorted(formulas):
            held = kept + [vocab.parse(formula)]
            if vocab.impossible([compiled.antecedent, compiled.consequent] + held) or _end_against(vocab, compiled, held):
                unsure.append(limit)
                break
    return unsure


def _verdict(vocab: Vocabulary, rule: dict, answers: list[dict], samples: int,
             changes: set[str] = frozenset(), agents: set[str] = frozenset(), new: set[str] = frozenset(),
             known: set[str] = frozenset(), counts: list[dict] = (), values: dict[str, int] | None = None,
             gets: dict[str, set[str]] | None = None, told: dict[str, dict[str, str]] | None = None,
             holders: dict[str, set[str]] | None = None, raised: set[str] = frozenset(),
             again: list[list[dict]] = (),
             ) -> tuple[str, list[dict], dict | None]:
    """What the solver says of one rule, given the model's answers about the code: (verdict, facts, end). Z3.

    "against the code"  the rule applies in a situation that the code allows
                        and cannot be obeyed in any; the facts are then only
                        those that are needed for that. `end` is None, or
                        the number that was held at an end of its range for
                        this (_end_against)
    "never applies"     the code allows no situation in which it applies
    "fine"              it can be obeyed
    "nothing known"     the answers agree on nothing about its symbols

    counts  the model's answers about what the rule counts against the limits (_counts_of)
    again   for each limit that was asked about again (_unsure), the answers'
            entries for it; each group is agreed on by itself
    values  the limits that have a number: name -> number, and for a limit
            of `raised` the number that the change gives it
    gets, told, holders  what the change gives to the names that it alters,
            and who has what in the code (_facts_of)
    """
    values = values or {}
    answers = [_facts_of(vocab, answer, set(changes), set(agents), new, known, set(values), gets, told,
                         rule.get("text", ""), holders) for answer in answers]
    facts = _agreed_facts(vocab, answers, samples)
    if counts:
        for group in [counts, *again]:
            answers += [_counts_of(vocab, rule, answer, values, raised) for answer in group]
            facts += _agreed_facts(vocab, answers[-len(group):], samples) if group else []
        for number, fact in enumerate(facts, start=1):
            fact["id"] = f"F{number}"
    if not facts:
        return "nothing known", [], None
    # _agreed_facts keeps the text and the formula of a fact; what it rests on is looked up again.
    rests = {fact["formula"].strip(): fact["rests_on"] for answer in answers for fact in answer["facts"]}
    for fact in facts:
        fact["rests_on"] = rests.get(fact["formula"], rests.get(fact["formula"][1:-1].strip(), []))
    compiled = vocab.rule(rule)
    formulas = [vocab.parse(fact["formula"]) for fact in facts]
    if vocab.impossible([compiled.antecedent] + formulas):
        return "never applies", facts, None
    end, held = None, []
    if not vocab.impossible([compiled.antecedent, compiled.consequent] + formulas):
        end = _end_against(vocab, compiled, formulas)
        if end is None:
            return "fine", facts, None
        held = [vocab.variables[end["symbol"]] == end["value"]]
    # The facts that are needed: one is left out if the rule cannot be obeyed without it either.
    needed = list(range(len(facts)))
    for index in range(len(facts)):
        rest = [formulas[other] for other in needed if other != index]
        if vocab.impossible([compiled.antecedent, compiled.consequent] + held + rest):
            needed.remove(index)
    return "against the code", [facts[index] for index in needed], end


def against(llm: LLM, models: list[dict], changed: list[set[str]], catalog: dict, says: str = "",
            samples: int = 8, temperature: float = 0.7, new: set[str] = frozenset(),
            specs: set[str] = frozenset()) -> list[dict]:
    """The rules of a change that demand what the code does not allow, as findings.

    models   the formal models of the change: one for its document, or one
             for each part of a large project. Every one holds its rules.
    changed  for each model, the ids of the rules that the change added or modified
    says     what the change says of itself (`said`)
    new      the names that are new with the change (`new_names`)
    specs    the names of the change's capabilities (`capabilities`)

    Each model gets "code_alters", the names that the change alters,
    "code_not_altered", the names that were listed as altered and of which
    the change does not say that their code changes (`confirmed`),
    "code_gives", what the model said of the things that rules need from a
    name that the change alters without naming what it gets (`gives`), and
    "code_rules", what was found for every rule: its id, the names it is
    about, the facts of the code about its symbols (text, formula, support,
    rests_on), the verdict, and "at_end" if the verdict holds with a number
    at an end of its range. A finding is {"type": "code", "rules": [id],
    "code_facts": [...], "names": [...], "model": the index of the first
    model that has it}, with "at_end" where that applies, and for a change
    in parts "parts": "5/24", found in 5 of the 24 parts.
    """
    alters, others = confirmed(llm, says, catalog, altered(llm, says, catalog, samples, temperature), set(new),
                               samples, temperature, set(specs))
    changes = {entry["name"] for entry in alters}
    gets = {entry["name"]: set(entry["gets"]) for entry in alters}
    agents = {entry["name"] for entry in catalog["names"] if entry["kind"] == "agent"}
    known = {entry["name"] for entry in catalog["names"]}
    # A limit that the change alters is counted against the number that the change gives it. Where the change
    # gives none that can be read, it is not counted against: the catalog has the number that it had before.
    raised = {entry["name"]: entry["value"] for entry in alters if "value" in entry}
    values = {entry["name"]: raised.get(entry["name"], entry["value"]) for entry in catalog["names"]
              if isinstance(entry.get("value"), int) and not isinstance(entry.get("value"), bool)
              and (entry["name"] not in changes or entry["name"] in raised)}
    # Who has what: the connections of the catalog, without those that start at a setting ("names", "limits").
    settings = {entry["name"] for entry in catalog["names"] if "value" in entry}
    holders: dict[str, set[str]] = {}
    for connection in catalog["connections"]:
        if connection["from"] not in settings:
            holders.setdefault(connection["to"], set()).add(connection["from"])

    def brings(entry: dict) -> str:
        if entry["gets"]:
            return f"gets {', '.join(entry['gets'])}"
        return f"value {entry['value']}" if "value" in entry else entry["how"]

    brought = "\n".join(f"- {entry['name']}: {brings(entry)}" for entry in alters) or "- nothing of the names below"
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

    def requirement(item: tuple) -> str:
        index, _, rule, symbols = item
        listing = _symbol_list([symbol for symbol in models[index]["symbols"] if symbol["name"] in symbols])
        return f"The symbols:\n{listing}\n\nThe requirement:\n{rule['id']}: {rule['text']}"

    def ask(item: tuple) -> tuple[list[str], list[dict], list[dict]]:
        names = _ask_names(llm, item[2], catalog, samples, temperature)
        if not names:
            return [], [], []
        answers = llm.ask(CODE_SYSTEM, f"What the change alters in the code:\n{brought}\n\nWhat the code says:\n"
                          f"{knowledge(catalog, set(names), raised)}\n\n{requirement(item)}",
                          _code_schema(names), samples=samples, temperature=temperature)
        # The calls are counted against every limit of the catalog, not only against the limits among the
        # rule's names: "the ledger makes 4 calls of each of three tools" is about the ledger, and its 6 moves
        # were never asked about (experiments.md 9.36).
        counts = llm.ask(LIMITS_SYSTEM, f"What the code says:\n{knowledge(catalog, set(names) | set(values), raised)}"
                         f"\n\n{requirement(item)}", _limits_schema(list(values)), samples=samples,
                         temperature=temperature) if values else []
        return names, answers, counts

    with ThreadPoolExecutor(max_workers=32) as pool:  # LLM calls only; Z3 below
        asked = list(pool.map(ask, items))
    # A name that the change alters, and of which it names nothing that it gets: where an answer says that
    # this one has no means for a thing of the code, the model is asked whether the change gives it that thing.
    # Not asked about are those who have things themselves: "the pumps pass work to the gates" needs no tool.
    unnamed = {name for name in changes if not gets[name]}
    actors = set().union(*holders.values()) if holders else set()
    pairs = sorted({(name, thing) for _, answers, _ in asked for answer in answers for need in answer["needs"]
                    if need["code"] == "no means for it"
                    for name in _named(need["who"], unnamed) for thing in _means(need, known) - changes - actors})
    told = gives(llm, says, catalog, pairs, samples, temperature) if pairs else {}
    for formal in models:
        formal["code_alters"], formal["code_not_altered"], formal["code_rules"] = alters, others, []
        formal["code_gives"] = [{"name": name, "thing": thing, "yes": support}
                                for name, things in told.items() for thing, support in things.items()]

    def judge(position: int, again: list[list[dict]] = ()) -> tuple[str, list[dict], dict | None]:
        (_, vocab, rule, _), (_, answers, counts) = items[position], asked[position]
        return (_verdict(vocab, rule, answers, samples, changes, agents, set(new), known, counts, values, gets, told,
                         holders, set(raised), again) if answers else ("nothing known", [], None))

    verdicts = [judge(position) for position in range(len(items))]
    # A limit that too few answers count, where with their count the rule cannot be obeyed, is asked about
    # again: the same question, every limit shown, with that limit named above all; of the 8 answers more than
    # half have to count it. Shown alone, a limit drew counts that belong to another: "12 steps of an agent"
    # got the whole run of a change that raises the run's budget to 60 (experiments.md 9.36).
    again = [(position, limit) for position, (verdict, facts, _) in enumerate(verdicts)
             if verdict in ("fine", "nothing known") and asked[position][2]
             for limit in _unsure(items[position][1], items[position][2], asked[position][2], values, set(raised),
                                  facts)]

    def ask_again(pair: tuple) -> list[dict]:
        position, limit = pair
        answers = llm.ask(LIMITS_SYSTEM, f"What the code says:\n{knowledge(catalog, set(asked[position][0]) | set(values), raised)}"
                          f"\n\n{requirement(items[position])}\n\nAbove all: does the requirement make anything happen "
                          f"that {limit} counts?", _limits_schema(list(values)), samples=samples, temperature=temperature)
        return [{"limits": [entry for entry in answer["limits"] if entry["limit"] == limit]} for answer in answers]

    with ThreadPoolExecutor(max_workers=32) as pool:  # LLM calls only; Z3 below
        answered = list(pool.map(ask_again, again))
    asked_again: dict[int, dict[str, list[dict]]] = {}
    for (position, limit), answers in zip(again, answered):
        asked_again.setdefault(position, {})[limit] = answers
    for position, groups in asked_again.items():
        verdicts[position] = judge(position, list(groups.values()))
    merged: dict[str, dict] = {}
    for position, ((index, _, rule, _), (names, _, _), (verdict, facts, end)) in enumerate(zip(items, asked, verdicts)):
        at_end = {"at_end": end} if end else {}
        again_for = {"asked_again": sorted(asked_again[position])} if position in asked_again else {}
        models[index]["code_rules"].append({"rule": rule["id"], "names": names, "facts": facts, "verdict": verdict,
                                            **at_end, **again_for})
        if verdict == "against the code":
            finding = merged.setdefault(rule["id"], {"type": "code", "rules": [rule["id"]], "code_facts": facts,
                                                     "names": names, "model": index, "found": 0, **at_end})
            finding["found"] += 1
    for finding in merged.values():
        found = finding.pop("found")
        if len(models) > 1:
            finding["parts"] = f"{found}/{len(models)}"
    return list(merged.values())
