"""Find the conflicts, gaps and ambiguities of a formal model (stage 2). Z3 only, no LLM.

The input is a formal.json dict (symbols, background and rules; plan.md section 6).
The output is a list of findings, each a plain dict ready for findings.json:

    {"type": "conflict",  "rules": [...], "when": {...}}
    {"type": "conflict",  "rules": [...], "facts": [...], "when": {...}}
    {"type": "gap",       "when": {...}}
    {"type": "ambiguity", "rule": "...", "status": ..., "found_by": ...,
                          "readings": [...], "differs_when": {...}}

"when" is a witness: a concrete situation (symbol -> value) you can read. A conflict
with a "facts" list holds only if those assumed facts are true; one without is proven
from the requirements alone. A finding that's likely a false alarm is kept, but marked
doubtful with one of the marks in DOUBTS. A conflict or gap that goes away with the
other reading of an ambiguous rule says so in "depends_on_reading", and the ambiguity
lists what its other reading changes in "other_reading" (_try_other_readings).

There are two entry points:

    analyze         the defects of one formal.json: ambiguities, conflicts, gaps
    find_scenarios  behaviours one formal.json allows or forbids (not defects)

Every rule is an implication `antecedent => consequent`, so a rule only says something
in the situations where its antecedent holds. Both checks build on that: conflicts
force antecedents to hold, gaps force them not to.
"""

import itertools
from dataclasses import dataclass

import z3

from .logic import SOLVER_TIMEOUT_MS, Rule, Vocabulary

# When find_gaps searches over all situations (no events to go by), it reports at
# most this many uncovered ones.
MAX_GAPS = 3

# The marks of a finding that's likely a false alarm, each with the remark the report
# makes of it in its overview. The comment says where each mark is set.
DOUBTS = {
    "doubted_by": "the assumed facts say this situation cannot happen",  # _search, find_gaps
    "simultaneous_events": "needs two events at the same moment",  # _search
    "beyond_example": "the situation says more than the example does",  # _mark_examples
    "different_things": "the two requirements speak of two different things",  # _mark_different_things
    "apart_in_words": "as they are written, the two requirements do not clash",  # _mark_apart
}


def more_than_half(count: int, of: int) -> bool:
    """Return True if `count` is more than half of `of`.

    That's the majority a translation, an assumed fact, a link or a counted answer needs to stand.
    """
    return 2 * count > of


def is_doubtful(finding: dict) -> bool:
    """Return True if the finding has one of the marks of a likely false alarm (DOUBTS)."""
    return any(finding.get(mark) for mark in DOUBTS)


@dataclass(frozen=True)
class Switches:
    """The parts of `analyze` that can be left out: each is used unless its switch is False.

    They're for the experiments, which score the same formal models with and without a
    part, and for probe.ask_clash_in_words, which needs the conflicts alone.
    """

    questions: bool = True      # the answers of probe.ask_about_each_rule about other readings (settled)
    link_checks: bool = True    # leave out the links and facts that probe.ask_about_each_rule rejected
    readings: bool = True       # which findings depend on the reading of an ambiguous rule (_try_other_readings)
    every_example: bool = True  # each example of a conflict must pass both tests of _mark_examples (False: one will do)
    own_case: bool = True       # the second of those two tests (False: the first alone)
    things: bool = True         # the answers of probe.ask_same_thing (_mark_different_things)
    words: bool = True          # the answers of probe.ask_clash_in_words (_mark_apart)
    ends: bool = True           # try a number of the conditions at each end of its range (clashing_end)


def analyze(formal: dict, max_group: int = 3, use: Switches = Switches()) -> list[dict]:
    """Run every check on one formal.json and return all findings.

    max_group  how many rules the conflict search makes apply together
               (1 = each rule alone, 2 = also every pair, 3 = also every triple)
    use        the parts to leave out, for an experiment (Switches)
    """
    vocab = Vocabulary(formal["symbols"])
    # Each rule with the status that the answers of probe.ask_about_each_rule give it (see settled).
    decided = [settled(rule, use.questions) for rule in formal["rules"]]
    # The assumed facts, fact id -> formula (the "background" list of formal.json).
    # They're the LLM's guesses about what the symbols mean, so they may only ADD
    # conflicts, or cast doubt on a conflict or a gap.
    facts = {fact["id"]: vocab.parse(fact["formula"]) for fact in formal.get("background", [])
             if not (use.link_checks and fact.get("check", {}).get("verdict") == "rejected")}
    # A rejected rule has no stable translation, so it can't be checked; it's
    # reported as an ambiguity instead.
    rules = [vocab.rule(r) for r in decided if r.get("status") != "rejected"]
    ambiguities = find_ambiguities(decided)
    # A spec about whole runs ("situation": "run", formalize): several things
    # happen in a run, so two events in one conflict are no reason for doubt.
    whole_run = formal.get("situation") == "run"
    conflicts = find_conflicts(vocab, rules, facts, max_group, whole_run, use.ends)
    _mark_special_cases(vocab, rules, conflicts)
    _mark_examples(vocab, rules, facts, conflicts, {rule["id"] for rule in formal["rules"] if rule.get("example")},
                   use.every_example, use.own_case)
    if use.things:
        _mark_different_things(formal, conflicts)
    if use.words:
        _mark_apart(formal, conflicts)
    # The rules that a change removes (change.after_model). They take no part in
    # any check, and only show which gap the change opened.
    lost = [vocab.rule(rule) for rule in formal.get("removed_rules", []) if rule.get("status") != "rejected"]
    gaps = find_gaps(vocab, rules, doubt=facts, lost=lost)
    if use.readings:
        _try_other_readings(vocab, decided, rules, facts, max_group, ambiguities, conflicts, gaps, whole_run,
                            use.ends)
        # The ambiguities whose answer changes another finding come first.
        ambiguities.sort(key=lambda finding: not any(finding.get("other_reading", {}).values()))
    return ambiguities + conflicts + gaps


def _mark_examples(vocab: Vocabulary, rules: list[Rule], facts: dict, conflicts: list[dict],
                   examples: set, every: bool = True, own_case: bool = True) -> None:
    """Mark the conflicts that need more than an example says ("beyond_example"; plan.md 5.2).

    An example describes one concrete case, not a rule for all cases:
        R9   "WHEN dana asks to return parcel k7 AND k7 was delivered
              THEN book_return is called once ..."
        R10  "WHEN the same request runs while k7 is still in the warehouse
              THEN book_return is never called ..."
    Read as rules, the two clash for a parcel that was delivered and is still in the
    warehouse, but R9 doesn't say its parcel is there. A conflict with an example that
    fails a test of describes_situation is kept, and marked doubtful with the ids of those
    examples. `examples` are the ids of the rules marked "example" (`speccheck
    --examples`); `every` and `own_case` are switches of the experiments (Switches).
    """
    by_id = {rule.id: rule for rule in rules}
    given = list(facts.values())

    def describes_situation(example: Rule, others: list[Rule]) -> bool:
        """Return True if the example's own case says that the conflict's situation happens.

        It takes two tests. 1: its own case (its condition and what it demands, with the
        assumed facts) entails the conditions of the other rules, so the example itself
        says they apply. 2: its own case can't be when the other rules are obeyed.
        """
        case = given + [example.antecedent, example.consequent]
        if vocab.impossible(case) or not all(vocab.implies(case, other.antecedent) for other in others):
            return False
        return not own_case or vocab.impossible(case + [other.formula for other in others])

    for finding in conflicts:
        chosen = [by_id[rule_id] for rule_id in finding["rules"]]
        inside = [rule for rule in chosen if rule.id in examples]
        short = [example for example in inside
                 if not describes_situation(example, [rule for rule in chosen if rule is not example])]
        if short and (every or len(short) == len(inside)):
            finding["beyond_example"] = [rule.id for rule in short]


def _mark_different_things(formal: dict, conflicts: list[dict]) -> None:
    """Mark the conflicts of two rules that speak of two different things ("different_things").

    Where more than half of the answers of probe.ask_same_thing (which has the example) say
    "different", the conflict of exactly those two rules is kept, and marked doubtful:
        "different_things": {"answers": "8/8",
                             "about": {"R3": "who makes a call of ask_ramp_chief or call_tug",
                                       "R33": "who makes a call of open_night_shift"}}
    """
    asked = {frozenset(pair["rules"]): pair for pair in formal.get("thing_pairs", [])}
    for finding in conflicts:
        pair = asked.get(frozenset(finding["rules"]))
        if pair is None:
            continue
        total = sum(pair["answers"].values())
        if more_than_half(pair["answers"].get("different", 0), total):
            finding["different_things"] = {"answers": f"{pair['answers']['different']}/{total}",
                                           "about": dict(zip(pair["rules"], pair.get("about", ["", ""])))}


def _mark_apart(formal: dict, conflicts: list[dict]) -> None:
    """Mark the conflicts of two rules that don't clash as they're written ("apart_in_words").

    Where more than half of the answers of probe.ask_clash_in_words (which has the example) say
    "apart", the conflict of exactly those two rules is kept, and marked doubtful:
        "apart_in_words": {"answers": "7/8",
                           "said": "A demands no success only for a flagged vehicle; v4 is not flagged ..."}
    """
    asked = {frozenset(pair["rules"]): pair for pair in formal.get("word_pairs", [])}
    for finding in conflicts:
        pair = asked.get(frozenset(finding["rules"]))
        if pair is None:
            continue
        total = sum(pair["answers"].values())
        if more_than_half(pair["answers"].get("apart", 0), total):
            finding["apart_in_words"] = {"answers": f"{pair['answers']['apart']}/{total}", "said": pair.get("said", "")}


def weakness(finding: dict) -> tuple:
    """Return a sort key for change.combine_parts: not doubtful first, then proven from the rules alone."""
    return (is_doubtful(finding), "facts" in finding)


# ------------------------------------------------------------------- ambiguity


def settled(rule: dict, questions: bool = True) -> dict:
    """Return the rule with the status that the answers of probe.ask_about_each_rule give it (_answered).

    With `questions` False, the rule stays as formalize left it.
    """
    if rule.get("status") == "rejected":
        return rule
    return _answered(rule) if questions else rule


def _answered(rule: dict) -> dict:
    """Return the rule with the status that the answers of probe.ask_about_each_rule give it.

    If the translation gets more than half of the answers about every other reading, it
    stands, even when its samples had split (the split was noise). Otherwise the words
    leave the choice open: the rule is ambiguous, and the author is asked which reading
    is meant. A rule without such questions stays as it is.
    """
    probes = rule.get("probes", [])
    if not probes:
        return rule

    def stands(probe: dict) -> bool:
        if "verdict" in probe:  # a probe saved with its own verdict ("confirmed" or "ambiguous") keeps it
            return probe["verdict"] == "confirmed"
        answers = probe["answers"]
        total = sum(answers.values())
        return total == 0 or more_than_half(answers["translation"], total)

    open_ = [probe for probe in probes if not stands(probe)]
    if not open_:
        return {**rule, "status": "accepted"}
    # The other reading against which the translation got the fewest answers.
    probe = min(open_, key=lambda candidate: candidate["answers"]["translation"])
    return {**rule, "status": "ambiguous", "found_by": "questions", "answers": probe["answers"],
            "alternative": {key: probe[key] for key in ("reading", "antecedent", "consequent")},
            "differs_when": probe["situations"][0]["when"] if probe["situations"] else {}}


def find_ambiguities(rules: list[dict]) -> list[dict]:
    """Report the rules that couldn't be pinned down to one meaning.

    `rules` are the rule dicts of formal.json, as settled() decided them. Each finding
    says in "found_by" how the rule was found: "samples" (its translations split by
    meaning, formalize._judge), "questions" (the answers of probe.ask_about_each_rule) or "empty"
    (its translation demands nothing).
    """
    def reading(translation: dict) -> str:
        """Return one reading as text: the model's sentence plus the exact logic.

        The sentences of two readings can sound alike while the logic differs
        ("= 5" versus ">= 5"), so the logic is what makes them comparable.
        """
        return (f"{translation['reading']} "
                f"[in logic: {translation['antecedent']} => {translation['consequent']}]")

    findings = []
    for rule in rules:
        if rule.get("status") not in ("ambiguous", "rejected"):
            continue
        alternative = rule.get("alternative", {})
        finding = {
            "type": "ambiguity",
            "rule": rule["id"],
            "status": rule["status"],                 # "ambiguous": ask; "rejected": must be rewritten
            "found_by": rule.get("found_by", "samples"),
            "split": rule.get("clusters", []),        # how the samples divided, e.g. [5, 3]
            # The translation's reading and the other one (none if no sample was usable).
            "readings": [reading(t) for t in (rule, alternative) if "reading" in t],
            # A situation in which the two readings demand different things.
            "differs_when": rule.get("differs_when", {}),
        }
        if rule.get("empty"):  # its translation demands nothing (formalize._judge)
            finding["found_by"] = "empty"
        if "answers" in rule:  # how the answers to the questions fell
            finding["answers"] = rule["answers"]
        findings.append(finding)
    return findings


def _try_other_readings(vocab: Vocabulary, decided: list[dict], rules: list[Rule], facts: dict,
                        max_group: int, ambiguities: list[dict], conflicts: list[dict],
                        gaps: list[dict], whole_run: bool = False, ends: bool = True) -> None:
    """Say which findings depend on the reading chosen for an ambiguous rule (plan.md 5.7).

    The checks use the first reading of an ambiguous rule. Here each such rule is tried
    with its other reading, one at a time, the other rules as they are:
        R3   "WHEN the number of failed attempts reaches 5 THEN lock the account"
             reading 1  (= failed_attempts 5)       reading 2  (>= failed_attempts 5)
        gap  "6 failed attempts, no password submitted": with reading 2, R3 applies there
    No finding is removed or added. A conflict or gap that's gone with the other reading
    gets "depends_on_reading": {"R3": "lock at 5 or more failed attempts"}, and the
    ambiguity gets "other_reading": {"removes": [[rule ids], ...], "adds": [...],
    "covers_gaps": 1}. `decided` holds the rule dicts as settled() left them, and `rules`
    the compiled ones the checks used.
    """
    reported = {frozenset(conflict["rules"]) for conflict in conflicts}
    position = {rule["id"]: index for index, rule in enumerate(decided)}
    finding_of = {finding["rule"]: finding for finding in ambiguities}

    def in_document_order(groups) -> list[list[str]]:
        return sorted(sorted(group, key=position.get) for group in groups)

    for rule in decided:
        other = rule.get("alternative", {})
        if rule.get("status") != "ambiguous" or "antecedent" not in other:
            continue
        try:
            reading = vocab.rule({"id": rule["id"], "trigger": rule.get("trigger"), **other})
        except ValueError:
            continue  # the other reading isn't a formula over the symbols
        variant = [reading if compiled.id == rule["id"] else compiled for compiled in rules]

        found = {frozenset(conflict["rules"])
                 for conflict in find_conflicts(vocab, variant, facts, max_group, whole_run, ends)}
        for conflict in conflicts:
            if frozenset(conflict["rules"]) not in found:
                conflict.setdefault("depends_on_reading", {})[rule["id"]] = other.get("reading", "")

        # A gap stays a gap when, in its situation, still no conditional rule can
        # apply (rules that always apply don't count, as in find_gaps).
        conditions = [compiled.antecedent for compiled in variant
                      if not vocab.impossible([z3.Not(compiled.antecedent)])]
        covered = [gap for gap in gaps
                   if not conditions
                   or not vocab.impossible(vocab.assignment(gap["when"]) + [z3.Or(conditions)])]
        for gap in covered:
            gap.setdefault("depends_on_reading", {})[rule["id"]] = other.get("reading", "")

        finding_of[rule["id"]]["other_reading"] = {
            "removes": in_document_order(reported - found),
            "adds": in_document_order(found - reported),
            "covers_gaps": len(covered),
        }


# -------------------------------------------------------------------- conflicts


def find_conflicts(vocab: Vocabulary, rules: list[Rule], facts: dict, max_group: int,
                   whole_run: bool = False, ends: bool = True) -> list[dict]:
    """Find the situations in which the rules can't all be obeyed.

    The search (_search) runs twice: first with the rules alone, so what it finds is
    proven from the requirements; then with the assumed facts added, keeping only the
    conflicts that need a fact and that no conflict of the first run explains.
    """
    # The facts are the LLM's guesses. So a fact can add a finding, which then lists the
    # facts it depends on, but it never removes one: taken as hard truths in a single
    # run, one wrong fact would make a real conflict disappear. What the facts may do to
    # a finding of the first run is cast doubt on it: if they say its situation can't
    # happen, it stays and gets "doubted_by". "At least 24 hours" and "less than 24
    # hours", as two yes/no symbols, can both be true for the solver; the fact that they
    # exclude each other marks the conflict.
    proven = _search(vocab, rules, {}, max_group, doubt=facts, whole_run=whole_run, ends=ends)
    if not facts:
        return proven
    assumed = _search(vocab, rules, facts, max_group, whole_run=whole_run, ends=ends)
    return proven + [
        finding for finding in assumed
        if "facts" in finding
        and not any(set(p["rules"]) <= set(finding["rules"]) for p in proven)
    ]


def _mark_special_cases(vocab: Vocabulary, rules: list[Rule], conflicts: list[dict]) -> None:
    """Say of a conflict of two rules when one applies only where the other does ("special_case").

    Real specs state a rule and, next to it, its exception:
        R1  "WHEN createChange(projectRoot, 'add-auth') is called THEN the system creates
             openspec/changes/add-auth/ directory"
        R2  "WHEN createChange(projectRoot, 'add-auth') is called and openspec/changes/add-auth/
             already exists THEN the system throws an error ..."
    The solver can't know what was meant, but it can prove the form: R2's condition
    entails R1's, and not the other way round. The conflict gets "special_case":
    {"general": "R1", "special": "R2"}. It stays a conflict, and not a doubtful one: R1
    doesn't say "unless".
    """
    by_id = {rule.id: rule for rule in rules}
    for finding in conflicts:
        if len(finding["rules"]) != 2:
            continue  # no mark for a conflict of three rules
        first, second = (by_id[rule_id] for rule_id in finding["rules"])
        first_is_special = vocab.implies([first.antecedent], second.antecedent)
        second_is_special = vocab.implies([second.antecedent], first.antecedent)
        if first_is_special != second_is_special:  # both: the same condition, no mark
            general, special = (second, first) if first_is_special else (first, second)
            # No mark when the general rule always applies: every rule is a special
            # case of such a rule.
            if not vocab.impossible([z3.Not(general.antecedent)]):
                finding["special_case"] = {"general": general.id, "special": special.id}


def _search(vocab: Vocabulary, rules: list[Rule], facts: dict, max_group: int,
            doubt: dict | None = None, whole_run: bool = False, ends: bool = True) -> list[dict]:
    """Search for conflicts once, taking the given facts (id -> formula) as true.

    Asking "can all rules hold together?" isn't enough: implications are all satisfied
    when no antecedent holds. So we pick a small group of rules, force their antecedents
    to hold, and ask two questions:

        1. Can that situation happen at all?           (must be satisfiable)
        2. Can all rules be obeyed in that situation?  (a conflict if not)

    doubt  facts that are NOT taken as true here, but checked against each conflict
           found: those that rule its situation out go into the finding's "doubted_by"
    ends   False leaves out the search at the ends of a range (for the experiments)
    """
    findings = []
    # Groups of rule ids already known to trigger a conflict. Any bigger group
    # containing one of them would only rediscover the same conflict.
    known_triggers: list[set] = []
    family = _families(vocab, rules, facts)
    screen = _Screen(rules, list(facts.values()))
    # The whole numbers in the condition of each rule: nearly always none.
    numbers = {id(rule): sorted(name for name in vocab.symbols_in(rule.antecedent)
                                if ends and z3.is_int(vocab.variables[name])) for rule in rules}

    for size in range(1, max_group + 1):
        for group in itertools.combinations(rules, size):
            ids = {rule.id for rule in group}
            if any(trigger <= ids for trigger in known_triggers):
                continue
            if len({family[id(rule)] for rule in group}) > 1:
                continue  # rules with no symbol in common can't clash (see _families)
            antecedents = [rule.antecedent for rule in group]
            # A condition can leave a number open: "for any n from 1 to 30". With n = 5 the
            # rules may be obeyed and with n = 30 not, so a group that the screen clears is
            # tried again with the number at each end of its range.
            end = None  # a number of the conditions, held at one end of its range
            if not screen.may_clash(group):
                open_numbers = sorted({name for rule in group for name in numbers[id(rule)]})
                end = screen.end_that_clashes(group, {name: vocab.variables[name] for name in open_numbers})
                if end is None:
                    continue  # nearly every group: the two questions below would find nothing
                antecedents.append(vocab.variables[end["symbol"]] == end["value"])
            # If one rule alone rules the situation out, the rules don't clash: the
            # situation is simply one the spec forbids. That happens when a symbol
            # is a condition in one rule and a demand in another, e.g. forcing "the
            # account is locked" (a condition) for an administrator, when another
            # rule says "never lock administrators". The same holds for one rule
            # together with the facts, so a conflict that depends on facts always
            # involves at least two rules.
            if screen.forbidden(group, antecedents[len(group):]):
                continue

            # Question 1: a situation where every rule of the group applies
            # (and which the facts allow).
            firing = list(facts.values()) + antecedents
            situation = vocab.model(firing)
            if situation is None:
                continue  # e.g. "inventory available" and "inventory unavailable"

            # Question 2: which rules (and facts), if any, make that situation impossible?
            culprits = _minimal_conflict(vocab, antecedents, rules, facts)
            if culprits is None:
                continue

            known_triggers.append(ids)
            culprit_rules, culprit_facts = culprits
            # Show only the symbols that the group's conditions talk about; the rest is noise.
            relevant = set().union(*(vocab.symbols_in(rule.antecedent) for rule in group))
            finding = {"type": "conflict", "rules": culprit_rules}
            if culprit_facts:  # the key is present only when the proof needs a fact
                finding["facts"] = culprit_facts
            finding["when"] = vocab.witness(situation, relevant)
            if end:  # {"symbol": "n", "value": 30, "end": "largest"}
                finding["at_end"] = end
            # Do the facts in `doubt` say that these rules can never apply
            # together? (No rules are passed: only the situation is tested.)
            excluded = _minimal_conflict(vocab, antecedents, [], doubt) if doubt else None
            if excluded:
                finding["doubted_by"] = excluded[1]
            # Does the conflict need two different events at the same moment? We
            # ask this of the triggers of the rules that clash, not of the group
            # that found the situation, which may hold more rules. A formal model
            # whose rules have no trigger, like the saved examples in specs/, has
            # its events in the antecedents only (_simultaneous_events).
            clashing = [rule for rule in rules if rule.id in culprit_rules]
            if all(rule.trigger is not None for rule in clashing):
                events = sorted({rule.trigger for rule in clashing if rule.trigger})
                events = events if len(events) >= 2 else []
            else:
                events = _simultaneous_events(vocab, firing)
            if events and not whole_run:  # in a whole run, several things happen
                finding["simultaneous_events"] = events
            findings.append(finding)

    # Keep each set of culprits once, and drop a conflict when a smaller reported
    # conflict is part of it: fixing the smaller one is the first thing to do.
    kept, seen = [], set()
    for finding in findings:
        culprits = frozenset(finding["rules"])
        explained = any(set(other["rules"]) < culprits for other in findings)
        if culprits not in seen and not explained:
            seen.add(culprits)
            kept.append(finding)
    return kept


class _Screen:
    """Quick answers for _search about a group of rules, from two solvers made once.

    A document of 39 rules has 9,900 groups of up to three, and nearly all have no
    conflict. So each group is put, as assumptions (the conditions of its rules), to:

        allowed   holds the facts                 can the group's situation happen?
        obeyed    holds the facts and all rules   can all rules be obeyed in it?

    The two work on copies of the formulas, in a Z3 context of their own. When a conflict
    has two explanations of the same size, which one Z3 names depends on what its context
    was asked before, and the thousands of questions asked here mustn't change how
    _search explains the few conflicts.
    """

    def __init__(self, rules: list[Rule], given: list):
        # given  the facts taken as true, as formulas
        self.ctx = z3.Context()
        self.given = [formula.translate(self.ctx) for formula in given]
        self.allowed = self._solver(given)
        self.obeyed = self._solver(given + [rule.formula for rule in rules])
        # By the Python object, not by the rule's id: ids come from the LLM and may repeat.
        self.condition = {id(rule): rule.antecedent.translate(self.ctx) for rule in rules}
        self.formulas = [rule.formula.translate(self.ctx) for rule in rules]

    def _solver(self, formulas) -> z3.Solver:
        solver = z3.Solver(ctx=self.ctx)
        solver.set("timeout", SOLVER_TIMEOUT_MS)
        solver.add(*[formula.translate(self.ctx) for formula in formulas])
        return solver

    def _situation(self, group, more) -> list:
        # more  formulas that hold besides the conditions of the group
        return [self.condition[id(rule)] for rule in group] + [formula.translate(self.ctx) for formula in more]

    def may_clash(self, group) -> bool:
        """Return True when the group's situation can happen and the rules can't all be obeyed in it."""
        conditions = self._situation(group, ())
        return self.allowed.check(*conditions) == z3.sat and self.obeyed.check(*conditions) == z3.unsat

    def forbidden(self, group, more=()) -> bool:
        """Return True when one rule alone, with the facts, rules the group's situation out."""
        conditions = self._situation(group, more)
        return any(self.allowed.check(*conditions, formula) == z3.unsat for formula in self.formulas)

    def end_that_clashes(self, group, numbers: dict) -> dict | None:
        """Return a number the group's conditions leave open, at an end of its range where the rules clash.

        `numbers` maps each name to its variable; clashing_end describes the result.
        """
        conditions = self._situation(group, ())
        return clashing_end(
            self.ctx, self.given + conditions,
            ((name, variable.translate(self.ctx)) for name, variable in numbers.items()),
            lambda held: (self.allowed.check(*conditions, held) == z3.sat
                          and self.obeyed.check(*conditions, held) == z3.unsat))


def clashing_end(ctx: z3.Context, situation: list, numbers, clashes) -> dict | None:
    """Return a whole number the situation leaves open, at an end of its range where the rules clash.

    "For any n from 1 to 30 ... water_tray succeeds n times" and "the steps of the run
    are at most 40" can both be obeyed with 5 trays, so the two questions of _search find
    nothing; with 30 trays they can't (plan.md 5.2). So Z3 finds the largest and the
    smallest value that `situation` (conditions and facts, in `ctx`) leaves each of
    `numbers` (name, variable), and `clashes(number == value)` says whether the rules
    can't be obeyed there. Only the ends are tried: limits and sums grow with the number,
    so a clash is at an end if it's anywhere. A side with no end (n is at least 1, and
    nothing says at most) isn't tried.

    Return {"symbol": "n", "value": 30, "end": "largest"} for the first end where they
    clash, or None.
    """
    for name, number in numbers:
        for end in ("largest", "smallest"):
            search = z3.Optimize(ctx=ctx)
            search.set("timeout", SOLVER_TIMEOUT_MS)
            search.add(*situation)
            goal = search.maximize(number) if end == "largest" else search.minimize(number)
            if search.check() != z3.sat:
                return None  # the situation can't happen
            value = search.upper(goal) if end == "largest" else search.lower(goal)
            if not z3.is_int_value(value):
                continue  # no end on this side
            if clashes(number == value):
                return {"symbol": name, "value": value.as_long(), "end": end}
    return None


def _families(vocab: Vocabulary, rules: list[Rule], facts: dict) -> dict[int, int]:
    """Sort the rules into families that share symbols, directly or through other rules and the facts.

        R1   order_submitted => order_fulfilled          family 0
        R5   order_canceled  => (not order_fulfilled)    family 0: shares order_fulfilled
        P1   page_printed    => counter_raised           family 1: nothing in common

    Rules of two families can't contradict each other: the solver can obey each family
    without looking at the other. So _search skips a group with rules of two families,
    which saves most of the work in a document made of unrelated parts.

    Return id(rule) -> the number of its family. The key is the Python object, not the
    rule's own id: the ids come from the LLM and may repeat.
    """
    head: dict[str, str] = {}  # symbol -> a symbol nearer to the one that names its family

    def name_of(symbol: str) -> str:
        while head.setdefault(symbol, symbol) != symbol:
            symbol = head[symbol]
        return symbol

    for formula in [rule.formula for rule in rules] + list(facts.values()):
        symbols = sorted(vocab.symbols_in(formula))
        for other in symbols[1:]:
            head[name_of(other)] = name_of(symbols[0])

    numbers: dict[str, int] = {}
    families = {}
    for rule in rules:
        symbols = sorted(vocab.symbols_in(rule.formula))
        # A rule without any symbol ("true => true") is a family of its own.
        name = name_of(symbols[0]) if symbols else f"rule {id(rule)}"
        families[id(rule)] = numbers.setdefault(name, len(numbers))
    return families


def _simultaneous_events(vocab: Vocabulary, forced: list) -> list[str]:
    """Return the events a conflict needs at the same moment, if it needs two or more; else [].

    Symbols marked "event" are things that happen at one moment (a request, a click). One
    snapshot lets any number of them happen together, but requirements are written for
    one at a time: a conflict that appears only when "a visitor signs up" while "a
    subscriber changes the address" is likely an artefact. This serves a formal model
    whose rules have no trigger (the saved examples in specs/): the events are looked for
    in `forced`, the facts and antecedents that the conflict's situation must satisfy.
    """
    names = sorted(vocab.events)
    events = [vocab.variables[name] for name in names]
    if len(events) < 2 or not vocab.impossible(forced + [z3.AtMost(*events, 1)]):
        return []
    situation = vocab.model(forced)
    if situation is None:
        return []
    return [name for name, event in zip(names, events)
            if z3.is_true(situation.eval(event, model_completion=True))]


def _minimal_conflict(vocab: Vocabulary, situation: list, rules: list[Rule],
                      facts: dict) -> tuple[list[str], list[str]] | None:
    """Return a minimal set of rules and facts that can't hold together in `situation`.

    The result is (rule ids, fact ids), none of them to spare; None when all the rules
    can be obeyed there (no conflict). Each rule and each fact gets an on/off switch (a
    fresh boolean). When Z3 finds that the switched-on parts can't all hold, it names
    the switches it needed for the contradiction (the "unsat core").
    """
    solver = vocab.solver(situation)
    # label -> formula. A ':' can't appear in a spec symbol, so a switch never clashes
    # with one. Facts come first, so they're the first to be dropped below, which gives
    # the explanation that leans on the fewest assumptions.
    parts = {f"fact:{fact_id}": formula for fact_id, formula in facts.items()}
    parts.update({f"rule:{rule.id}": rule.formula for rule in rules})
    switches = {label: z3.Bool(label, vocab.ctx) for label in parts}
    for label, formula in parts.items():
        solver.add(z3.Implies(switches[label], formula))

    # First try with the facts switched off: a contradiction that needs no fact
    # is the better explanation. Only then switch everything on.
    rules_only = [switches[label] for label in parts if label.startswith("rule:")]
    for switched_on in (rules_only, list(switches.values())):
        if solver.check(*switched_on) == z3.unsat:
            break
    else:
        return None  # the rules can all be obeyed, even with every fact on
    core = {switch.decl().name() for switch in solver.unsat_core()}
    needed = [label for label in parts if label in core]

    # Z3's core isn't guaranteed to be minimal. Try dropping each part in turn: if
    # the contradiction survives without it, the part wasn't needed.
    for label in list(needed):
        others = [other for other in needed if other != label]
        if solver.check(*(switches[other] for other in others)) == z3.unsat:
            needed = others

    def ids(kind: str) -> list[str]:
        """Return the ids of the needed parts of one kind ("rule" or "fact")."""
        return [label.split(":", 1)[1] for label in needed if label.startswith(kind + ":")]

    return ids("rule"), ids("fact")


# ------------------------------------------------------------------------- gaps


def find_gaps(vocab: Vocabulary, rules: list[Rule], by_event: bool = True,
              doubt: dict | None = None, lost: list[Rule] = ()) -> list[dict]:
    """Find situations in which no rule says what the system must do (plan.md 5.4).

    A situation is uncovered when the antecedent of every conditional rule is false.
    When the rules react to events (formalize._read marks them), we ask once for each
    event, with no other event at the same moment:

        rules  "WHEN a courier scans a parcel AND a compartment is free THEN ..."
        gap    parcel_scanned TRUE, compartment_free FALSE: no rule applies
               -> {"type": "gap", "event": "parcel_scanned", "when": {...}}

    Then comes one gap in which no event happens, marked "quiet": True. Without events to
    go by, or with by_event=False, the search is over all situations, at most MAX_GAPS
    gaps. The assumed facts in `doubt` (id -> formula) never remove a gap, but can mark
    it doubtful (one_gap). `lost` are the rules a change removes (change.py), and `rules`
    those that stay: a gap that a lost rule leaves open gets "opened_by" (see below).
    """
    # Rules that always apply ("SHALL NOT place any order on backorder") are constraints,
    # not responses to a situation, so they don't count as coverage.
    conditional = [
        rule for rule in rules
        # "not antecedent" is impossible  <=>  the antecedent is always true.
        if not vocab.impossible([z3.Not(rule.antecedent)])
    ]
    if not conditional:
        return []
    antecedents = [rule.antecedent for rule in conditional]
    nothing_fires = [z3.Not(antecedent) for antecedent in antecedents]
    # Only symbols used in some antecedent can decide whether a rule fires.
    relevant = set().union(*(vocab.symbols_in(antecedent) for antecedent in antecedents))

    def search(given: list, limit: int, keep: frozenset = frozenset()) -> list[dict]:
        """Return up to `limit` different gaps among the situations in which `given` holds.

        keep  symbols that stay in the situation shown: the event that happens,
              or, for the gap without an event, the events that don't
        """
        found = []
        already_found = []  # formulas excluding the gaps found so far
        while len(found) < limit:
            situation = vocab.model(nothing_fires + given + already_found)
            if situation is None:
                break  # every (remaining) situation makes at least one rule apply
            when = vocab.witness(situation, relevant | keep)

            # Generalize the situation. Z3 returned one exact situation, but usually
            # only a few symbols matter. Drop a symbol if, with the others fixed, no
            # value of it could make any rule apply.
            for name in list(when):
                rest = {k: v for k, v in when.items() if k != name}
                if name not in keep and vocab.impossible(vocab.assignment(rest) + [z3.Or(antecedents)]):
                    when = rest

            found.append({"type": "gap", "when": when})
            if not when:
                break  # no symbol matters: no rule can ever apply, nothing more to find
            # Exclude this whole family of situations and look for a different gap.
            already_found.append(z3.Not(z3.And(vocab.assignment(when))))
        return found

    def doubted(given: list) -> list[str]:
        """Return the facts that rule out every uncovered situation in which `given` holds."""
        excluded = _minimal_conflict(vocab, nothing_fires + given, [], doubt) if doubt else None
        return excluded[1] if excluded else []

    def one_gap(given: list, keep: frozenset) -> list[dict]:
        """Return the gap among the situations in which `given` holds.

        It's one the facts allow, if there is one. Otherwise it's the gap found without
        them, with "doubted_by": the facts that say it can't happen ("a slot is either
        free or taken", for a gap with a slot that's neither).
        """
        if doubt:
            allowed = search(given + list(doubt.values()), 1, keep)
            if allowed:
                return allowed
        return [{**gap, "doubted_by": doubted(given)} if doubt else gap
                for gap in search(given, 1, keep)]

    # The events some rule reacts to: named as its trigger, or used in its condition.
    reacted_to = sorted({rule.trigger for rule in conditional if rule.trigger}
                        | (vocab.events & relevant))
    if not by_event or not reacted_to:
        # Up to MAX_GAPS gaps over all situations; each one whose situations
        # the facts all rule out is marked.
        gaps = search([], MAX_GAPS)
        for gap in gaps:
            facts = doubted(vocab.assignment(gap["when"]))
            if facts:
                gap["doubted_by"] = facts
        return gaps

    happens = {name: vocab.variables[name] for name in sorted(vocab.events)}
    # First the gaps that a change opened. The situation is the one each lost rule was
    # written for: all of its events and no others, also when it names two ("a customer
    # buys credit" and "the payment is refused"), and its condition. If no rule applies
    # there now, that gap gets "opened_by", the id of the lost rule, and takes the place
    # of the usual gap for the event. A lost rule whose events no remaining rule reacts
    # to gives no gap: nothing reacts to that event any more, by decision.
    opened = {}  # event -> the gap that a lost rule for this event leaves open
    for rule in lost:
        its_events = ({rule.trigger} | vocab.symbols_in(rule.antecedent)) & vocab.events
        still_handled = sorted(its_events & set(reacted_to))
        if not still_handled or still_handled[0] in opened:
            continue  # nothing reacts to its events any more; or that event has its gap already
        only_these = [event if name in its_events else z3.Not(event) for name, event in happens.items()]
        # What the lost rule asked about stays in the situation shown.
        shown = frozenset(its_events | vocab.symbols_in(rule.antecedent))
        for gap in one_gap(only_these + [rule.antecedent], shown):
            opened[still_handled[0]] = {**gap, "opened_by": [rule.id]}

    findings = []
    for event in reacted_to:
        alone = [happens[event]] + [z3.Not(other) for name, other in happens.items() if name != event]
        for gap in [opened[event]] if event in opened else one_gap(alone, frozenset([event])):
            findings.append({"type": "gap", "event": event, **gap})
    nothing_happens = [z3.Not(event) for event in happens.values()]
    for gap in one_gap(nothing_happens, frozenset(vocab.events & relevant)):
        findings.append({**gap, "quiet": True})
    return findings


# -------------------------------------------------------------------- scenarios


def find_scenarios(formal: dict) -> list[dict]:
    """List behaviours the spec allows or forbids, for the author to confirm.

    Conflicts and gaps are defects. A scenario isn't: it's a consequence of the rules
    that the author may not have intended. Two kinds are proven here:

        accepted   what rule R demands may also happen when R doesn't apply
                   ("fulfil the order" is demanded when stock is available; is it
                   also allowed when stock isn't?)
        rejected   a situation the rules make impossible: rule Q applies in it, and
                   rule R alone rules it out (an administrator account that is locked)

    There can be many, and most are unremarkable, so explain.judge asks the LLM which
    ones are surprising, and only those are shown. Each is {"type": "scenario",
    "verdict": "accepted" | "rejected", "rules": [...], "when": {...}}.
    """
    vocab = Vocabulary(formal["symbols"])
    rules = [vocab.rule(r) for r in formal["rules"] if r.get("status") != "rejected"]
    everything = [rule.formula for rule in rules]
    scenarios = []

    # accepted: all rules hold, rule R doesn't apply, yet R's demand is met.
    for rule in rules:
        situation = vocab.model(everything + [z3.Not(rule.antecedent), rule.consequent])
        if situation is not None:
            relevant = vocab.symbols_in(rule.formula)
            scenarios.append({"type": "scenario", "verdict": "accepted", "rules": [rule.id],
                              "when": vocab.witness(situation, relevant)})

    # rejected: Q and R can apply together, but then R's demand can't be met.
    for forbidder in rules:
        for other in rules:
            if other is forbidder:
                continue
            both_apply = [other.antecedent, forbidder.antecedent]
            situation = vocab.model(both_apply)
            if situation is not None and vocab.impossible(both_apply + [forbidder.consequent]):
                relevant = vocab.symbols_in(z3.And(both_apply))
                scenarios.append({"type": "scenario", "verdict": "rejected",
                                  "rules": [forbidder.id, other.id],
                                  "when": vocab.witness(situation, relevant)})
    return scenarios
