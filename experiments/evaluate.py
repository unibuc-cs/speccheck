"""evaluate.py: how good is the formal check on specs with known defects?

    python -m experiments.evaluate --base-url http://localhost:18200/v1 --specs experiments/sets/eval2 --name E7_eval2
    python -m experiments.evaluate --rescore experiments/results/E7_eval2.json
    python -m experiments.evaluate --rescore experiments/results/E7_eval2.json --outcomes-base-url http://localhost:18200/v1 --name T22_eval2
    python -m experiments.evaluate --rescore experiments/results/E27_real4.json --conditions-base-url http://localhost:18200/v1 --name T33_real4

The first form asks the LLM. Every spec folder under --specs is formalized
`--runs` times, into one formal model each time. `--samples` is the number
of answers drawn per rule, fact list, link and question (default 8), and
`--temperature` their variety (default 0.7); formalize._read stays at 0.
Everything is saved to experiments/results/<name>.json: the formal models
with all raw answers, what each run asked of the LLM, the expected findings
and the prompts.

The third and fourth forms add questions of probe.py to saved runs that
were made without them: --outcomes-base-url those about pairs of outcomes
(probe.outcomes), --conditions-base-url those about the conditions of two
rules that clash (probe.conditions), and --applies-base-url,
--things-base-url and --words-base-url those of probe.applies, probe.things
and probe.words. --outcomes-again-base-url asks the first three again on
runs that have them, to compare two prompts on the same runs. The questions
need only the formal model, so on saved runs they do what they would have
done in the run itself, as long as the run has nothing that formalize asks
after them (see add_outcomes). Only what they add is saved, under the new
name, in a small file that names the runs it belongs to; --rescore on that
file loads both (see load).

All forms then score the saved runs with the solver and write
experiments/results/<name>.md. No GPU is needed for that, so the same runs can be
scored again after a change to checks.py, or under other settings.

What is counted, from the expected.json next to each spec (its keys: experiments/sets/README.md):

    planted conflicts found    over all (expected conflict, run) pairs
    unexpected conflicts       reported conflicts that were neither expected
                               nor "allowed"; on a clean spec: false alarms
    planted ambiguities found  over all (expected ambiguous rule, run) pairs
    ambiguity flags on clean   rules flagged as ambiguous in the clean specs
    the other reading          for each flagged rule: does its other reading
                               change a conflict or a gap? (reading_effects)
    planted gaps found         over all (expected gap, run) pairs; and the gaps
                               reported on clean specs (gap_scores)

The score is given for several ways of running the check ("configurations"),
each switching one part on or off. All are computed from the same LLM runs.

A folder with an openspec/ folder in it is an OpenSpec project with one change
(from eval11 on, experiments/sets/README.md). Its specs are merged with the change
(speccheck/change.py) and the merged document is what gets formalized. Such
cases are scored on their own (change_tables): only the findings that involve
the change count, as in the report of `speccheck --change`.

Only the first formal model of a saved run is scored (a few saved runs hold
more than one).
"""

import argparse
import json
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime
from pathlib import Path

from speccheck import formalize as formalize_module
from speccheck import probe as probe_module
from speccheck.change import Merged, about_change, after_model, changed_rules, merge, with_examples
from speccheck.checks import analyze, find_gaps, is_doubtful, settled
from speccheck.formalize import formalize
from speccheck.llm import LLM
from speccheck.logic import Vocabulary
from speccheck.probe import applies, conditions, outcomes, things

# How the check is run by default. Each configuration below changes some of it:
#   facts          use the assumed facts and links
#   max_group      rules triggered together at most, when hunting conflicts
#   questions      report the ambiguities found by probe.question
#   link_checks    leave out the links and facts that probe.question rejected
#   doubtful       count the conflicts marked doubtful (False: set them aside)
#   repair         keep the facts that the vote kept thanks to the parentheses
#                  repair (False: see without_repair)
#   outcomes       use the assumed facts of probe.outcomes (False: leave them
#                  out, and those of conditions and applies with them; see
#                  findings_of)
#   conditions, applies, parts
#                  use the assumed facts of probe.conditions, probe.applies,
#                  probe.parts
#   things, words  use the answers of probe.things and probe.words (checks.analyze)
#   ends           try a number at each end of its range (checks.analyze)
#   whole_run      read a run made with --whole-run as a whole run (False: as one moment)
#   examples       mark the examples of a change (--examples; False: read them as rules)
#   renames        use the answers about links that only rename (False: see without_renames)
#   every_example, own_case
#                  the two tests for examples (checks.analyze, checks._mark_examples)
# Some labels and comments below name a step. "step 6" is the sixth step of
# formalize: the questions of probe.py. A higher number is one of the design
# steps listed at the end of research_log.md.
DEFAULT = {"facts": True, "max_group": 3,
           "questions": True, "link_checks": True, "doubtful": True,
           "repair": True, "outcomes": True, "conditions": True,
           "whole_run": True, "examples": True, "renames": True, "every_example": True, "applies": True,
           "own_case": True, "things": True, "words": True, "parts": True, "ends": True}

CONFIGURATIONS = [
    ("default",                              {}),
    ("doubtful conflicts set aside",         {"doubtful": False}),
    ("without step 6 (no questions, nothing checked)", {"questions": False, "link_checks": False}),
    ("without step 6, doubtful set aside",   {"questions": False, "link_checks": False, "doubtful": False}),
    ("without checks of links and facts",    {"link_checks": False}),
    ("without assumed facts and links",      {"facts": False}),
    ("facts vote without the parentheses repair", {"repair": False}),
    ("without the questions about outcomes", {"outcomes": False}),
    ("without the questions about outcomes, doubtful set aside", {"outcomes": False, "doubtful": False}),
    ("without the questions about conditions", {"conditions": False}),
    ("without the questions about conditions, doubtful set aside", {"conditions": False, "doubtful": False}),
    # Step 44. They change something only in runs made with --whole-run or
    # --examples, or made since links that only rename are asked about.
    ("a run read as one moment, doubtful set aside", {"whole_run": False, "doubtful": False}),
    ("examples read as rules, doubtful set aside", {"examples": False, "doubtful": False}),
    ("links that only rename not asked about, doubtful set aside", {"renames": False, "doubtful": False}),
    # Step 45 (every_example): the mark for examples as it was in step 44.
    ("one example of a conflict is enough, doubtful set aside", {"every_example": False, "doubtful": False}),
    # Step 53 (own_case): the mark for examples as it was in step 45.
    ("an example need not exclude the other rules, doubtful set aside", {"own_case": False, "doubtful": False}),
    # Step 56: without the answers of probe.things (in runs made with it, or to which it was added).
    ("without the question whether two rules speak of the same thing, doubtful set aside",
     {"things": False, "doubtful": False}),
    # Step 58: without the answers of probe.words (in runs made with it, or to which it was added).
    ("without the question whether two rules clash as they are written, doubtful set aside",
     {"words": False, "doubtful": False}),
    # Step 59: without the facts of probe.parts, and without the search at the ends of a range.
    ("without the question whether one count is a part of another, doubtful set aside",
     {"parts": False, "doubtful": False}),
    ("without the ends of a range, doubtful set aside", {"ends": False, "doubtful": False}),
    ("without both of step 59, doubtful set aside", {"parts": False, "ends": False, "doubtful": False}),
    # Step 46: without the facts of probe.applies (in runs made with it, or to which it was added).
    ("without the questions whether a rule applies", {"applies": False}),
    ("without the questions whether a rule applies, doubtful set aside", {"applies": False, "doubtful": False}),
    ("pairs of rules only",                  {"max_group": 2}),
]

# Files that speccheck itself writes next to a spec; never the spec.
OUTPUT_FILES = ("report.md", "refined.md")

# Answers per rule and per fact list in a run saved without "samples_asked" (formalize's default then).
SAMPLES = 8


def one_run(job: tuple) -> dict:
    """Formalize one spec once.

    job = (base_url, spec, samples, temperature, whole_run); spec is the
    entry that collect() made for this spec. whole_run: the rules are about
    whole runs (--whole-run). Returns {"models": [the formal model], "cost": ...}
    or {"error": ...}; cost is what the run asked of the LLM: its requests,
    and the tokens of their prompts and of the answers. Runs in a worker
    process.
    """
    base_url, spec, samples, temperature, whole_run = job
    llm = LLM(base_url)
    # The rules of a change: the questions of probe.py take their pairs first.
    first = {label for label, scenario in spec["change"]["scenarios"].items()
             if scenario["status"] in ("added", "modified")} if "change" in spec else None
    try:
        # keep_samples: the raw LLM answers are saved too, for later study.
        models = [formalize(llm, spec["text"], samples, temperature, keep_samples=True,
                            whole_run=whole_run, first=first)]
    except Exception as error:  # a failed run is a result too, not a reason to stop the batch
        return {"error": str(error), "cost": dict(llm.usage)}
    if "change" in spec:
        # A change can only be scored if the scenario labels came back as rule
        # ids (`speccheck --change` stops otherwise). The models are kept anyway.
        try:
            for model in models:
                changed_rules(model, merged_of(spec))
        except ValueError as error:
            return {"error": str(error), "unlabelled": models, "cost": dict(llm.usage)}
    return {"models": models, "cost": dict(llm.usage)}


def merged_of(spec: dict) -> Merged:
    """The merged document of a change case, back from what collect() saved."""
    return Merged(text=spec["text"], **spec["change"])


def collect(base_url: str, specs_root: Path, runs: int, temperature: float,
            whole_run: bool = False, examples: str | None = None, samples: int = SAMPLES) -> dict:
    """Ask the LLM: formalize every spec under `specs_root`, `runs` times.

    samples      answers drawn per rule, fact list, link and question

    whole_run    the rules are about whole runs (`speccheck --whole-run`)
    examples     for the OpenSpec changes: the pattern of the scenarios that
                 are examples (`speccheck --examples`)
    """
    llm = LLM(base_url)
    specs = {}
    for expected_file in sorted(specs_root.glob("*/expected.json")):
        folder = expected_file.parent
        expected = json.loads(expected_file.read_text())
        if (folder / "openspec").is_dir():  # an OpenSpec project with one change
            change_dir = next(path for path in sorted((folder / "openspec" / "changes").iterdir())
                              if path.is_dir())
            merged = merge(change_dir, examples=examples)._asdict()
            specs[folder.name] = {"text": merged.pop("text"), "change": merged, **expected}
            continue
        spec_file = next(p for p in sorted(folder.glob("*.md")) if p.name not in OUTPUT_FILES)
        specs[folder.name] = {"text": spec_file.read_text(encoding="utf-8"), **expected}

    jobs = [name for name in specs for _ in range(runs)]
    began = time.time()
    with ProcessPoolExecutor(max_workers=32) as pool:
        results = list(pool.map(one_run, [(base_url, specs[name], samples, temperature, whole_run)
                                          for name in jobs]))
    return {
        "model": llm.model,
        "date": datetime.now().isoformat(timespec="seconds"),
        "seconds": round(time.time() - began),  # all runs, many at once on the server
        "runs_per_spec": runs,
        "samples": samples,
        "temperature": temperature,
        # Step 44: whole runs, and the pattern of the examples (the scenarios
        # that it matched have "example" in "specs").
        "whole_run": whole_run,
        "examples": examples,
        # The exact prompts, so the experiment can be understood after they change.
        "prompts": {"read": formalize_module.READ_SYSTEM,
                    "formalize": formalize_module.FORMALIZE_SYSTEM,
                    "facts": formalize_module.FACTS_SYSTEM,
                    "readings": probe_module.READINGS_SYSTEM,
                    "question": probe_module.QUESTION_SYSTEM,
                    "link": probe_module.LINK_SYSTEM,
                    "fact": probe_module.FACT_SYSTEM,
                    "outcomes": probe_module.OUTCOMES_SYSTEM,
                    "conditions": probe_module.CONDITIONS_SYSTEM,
                    "applies": probe_module.APPLIES_SYSTEM,
                    "things": probe_module.THINGS_SYSTEM,
                    "words": probe_module.WORDS_SYSTEM,
                    "read_more": formalize_module.READ_MORE},
        "specs": specs,
        "runs": [{"spec": name, **result} for name, result in zip(jobs, results)],
    }


def outcomes_one(job: tuple) -> dict:
    """probe.outcomes on one saved formal model. Runs in a worker process.

    job = (base_url, formal model, temperature, the rules of the change or
    None, the answers to draw per question). Returns the model with its
    "outcome_pairs" and the facts they gave, or {"error": ...}.
    """
    base_url, model, temperature, _, samples = job
    try:
        outcomes(LLM(base_url), model, Vocabulary(model["symbols"]), temperature, keep_answers=True, samples=samples)
        return model
    except Exception as error:  # one failed model is a result, not a reason to stop
        return {"error": str(error)}


def conditions_one(job: tuple) -> dict:
    """probe.conditions on one saved formal model, as outcomes_one does probe.outcomes."""
    base_url, model, temperature, _, samples = job
    try:
        conditions(LLM(base_url), model, Vocabulary(model["symbols"]), temperature, keep_answers=True,
                   samples=samples)
        return model
    except Exception as error:
        return {"error": str(error)}


def again_one(job: tuple) -> dict:
    """Ask probe.outcomes, probe.conditions and probe.applies again on one saved formal model that has them.

    They are asked in the order of formalize. conditions and applies choose
    their pairs with the facts of outcomes, so the three go together: their
    facts and pairs are dropped first (_without_pairs).
    job = (base_url, formal model, temperature, the rules of the change or None, the answers per question).
    """
    base_url, model, temperature, first, samples = job
    try:
        llm, vocab = LLM(base_url), Vocabulary(model["symbols"])
        _without_pairs(model)
        outcomes(llm, model, vocab, temperature, keep_answers=True, first=first, samples=samples)
        conditions(llm, model, vocab, temperature, keep_answers=True, first=first, samples=samples)
        applies(llm, model, vocab, temperature, keep_answers=True, first=first, samples=samples)
        return model
    except Exception as error:
        return {"error": str(error)}


def applies_one(job: tuple) -> dict:
    """probe.applies on one saved formal model, as outcomes_one does probe.outcomes; job[3]: the rules of the change."""
    base_url, model, temperature, first, samples = job
    try:
        applies(LLM(base_url), model, Vocabulary(model["symbols"]), temperature, keep_answers=True, first=first,
                samples=samples)
        return model
    except Exception as error:
        return {"error": str(error)}


def things_one(job: tuple) -> dict:
    """probe.things on one saved formal model, as applies_one does probe.applies; job[3]: the rules of the change."""
    base_url, model, temperature, first, samples = job
    try:
        things(LLM(base_url), model, Vocabulary(model["symbols"]), temperature, keep_answers=True, first=first,
               samples=samples)
        return model
    except Exception as error:
        return {"error": str(error)}


def words_one(job: tuple) -> dict:
    """probe.words on one saved formal model, as things_one does probe.things; job[3]: the rules of the change."""
    base_url, model, temperature, first, samples = job
    try:
        probe_module.words(LLM(base_url), model, temperature, keep_answers=True, first=first, samples=samples)
        return model
    except Exception as error:
        return {"error": str(error)}


def add_outcomes(data: dict, base_url: str, what: str = "outcomes") -> None:
    """probe.outcomes on every saved formal model, with the model at `base_url`; or, with `what`,
    probe.conditions, probe.applies, probe.things or probe.words.

    The runs must have been made without these questions: afterwards, every
    fact with "between" (of conditions: with "about": "conditions"; of
    applies: with "about": "applies") counts as added by this call (see
    additions). applies, things and words can also be asked again, on runs
    that have them: their earlier answers are dropped first, and what
    formalize asks after them is not asked again. With what="again"
    outcomes, conditions and applies are asked again on runs that have them
    (again_one): to compare two prompts of outcomes on the same runs.
    """
    def changed(run: dict) -> set | None:
        """The rules that the change of this run added or modified (None for a plain spec)."""
        change = data["specs"][run["spec"]].get("change")
        return change and {label for label, scenario in change["scenarios"].items()
                           if scenario["status"] in ("added", "modified")}

    pairs = [(model, changed(run)) for run in data["runs"] for model in run.get("models", [])]
    models = [model for model, _ in pairs]
    for model in models:
        if what == "applies":
            _without_applies(model)
        elif what == "again":
            _without_pairs(model)
        elif what == "things":  # probe.things gives no fact: asked again, its answers stand for the earlier ones
            model.pop("thing_pairs", None)
            model.pop("thing_pairs_skipped", None)
        elif what == "words":  # probe.words neither
            model.pop("word_pairs", None)
            model.pop("word_pairs_skipped", None)
    temperature = data.get("temperature", 0.7)
    samples = data.get("samples", SAMPLES)  # a file without it was made with 8
    one = {"outcomes": outcomes_one, "conditions": conditions_one, "applies": applies_one, "again": again_one,
           "things": things_one, "words": words_one}[what]
    with ProcessPoolExecutor(max_workers=32) as pool:
        done = list(pool.map(one, [(base_url, model, temperature, first, samples) for model, first in pairs]))
    failed = 0
    for model, result in zip(models, done):
        if "error" in result:
            failed += 1
        else:
            model.update(result)
    asked = {"outcomes": probe_module.OUTCOMES_SYSTEM, "conditions": probe_module.CONDITIONS_SYSTEM,
             "applies": probe_module.APPLIES_SYSTEM, "things": probe_module.THINGS_SYSTEM,
             "words": probe_module.WORDS_SYSTEM}
    data["prompts"].update({name: asked[name] for name in ("outcomes", "conditions", "applies")}
                           if what == "again" else {what: asked[what]})
    data[f"{what}_added"] = datetime.now().isoformat(timespec="seconds")
    data[f"{what}_failed"] = failed


PAIR_LISTS = ("outcome_pairs", "condition_pairs", "apply_pairs")


def _without_pairs(model: dict) -> None:
    """Take the questions of probe.outcomes, probe.conditions and probe.applies and their facts out of a model, in place."""
    model["background"] = [fact for fact in model["background"] if "between" not in fact]
    for name in PAIR_LISTS:
        model.pop(name, None)
        model.pop(f"{name}_skipped", None)


def _without_applies(model: dict) -> None:
    """Take the questions of probe.applies and their facts out of a formal model, in place."""
    model["background"] = [fact for fact in model["background"] if fact.get("about") != "applies"]
    model.pop("apply_pairs", None)
    model.pop("apply_pairs_skipped", None)


def additions(data: dict, source: Path, what: str = "outcomes") -> dict:
    """What add_outcomes added to the runs saved in `source`, as a file of its own."""
    lists = PAIR_LISTS if what == "again" else (
        {"outcomes": "outcome_pairs", "conditions": "condition_pairs", "applies": "apply_pairs",
         "things": "thing_pairs", "words": "word_pairs"}[what],)
    added = ((lambda fact: "between" in fact) if what in ("outcomes", "again")
             else (lambda fact: False) if what in ("things", "words")  # probe.things and probe.words give no fact
             else (lambda fact: fact.get("about") == what))
    prompts = ("outcomes", "conditions", "applies") if what == "again" else (what,)
    return {
        "source": source.as_posix(),
        f"{what}_added": data[f"{what}_added"],
        f"{what}_failed": data[f"{what}_failed"],
        "prompts": {name: data["prompts"][name] for name in prompts},
        # For each run, for each of its formal models: the pairs asked about
        # (with every answer) and the assumed facts they gave. With "again",
        # these stand for the pairs and facts of outcomes, conditions and
        # applies in the source.
        "added": [[{**{name: model[name] for name in lists + tuple(f"{n}_skipped" for n in lists) if name in model},
                    **({name: [] for name in lists[:1] if name not in model}),
                    "facts": [fact for fact in model["background"] if added(fact)]}
                   for model in run.get("models", [])] for run in data["runs"]],
    }


def load(raw_file: Path) -> dict:
    """Read saved runs. A file written by `additions` is put back on the runs it names."""
    data = json.loads(raw_file.read_text(encoding="utf-8"))
    if "source" not in data:
        return data
    runs = load(Path(data["source"]))  # the source may be such a file too
    for run, models in zip(runs["runs"], data["added"]):
        for model, added in zip(run.get("models", []), models):
            if "again_added" in data:   # outcomes, conditions, applies asked again: these stand for the earlier ones
                _without_pairs(model)
            elif "apply_pairs" in added:  # applies, perhaps asked again: these answers stand for the earlier ones
                _without_applies(model)
            model["background"] = model["background"] + added["facts"]
            model.update({key: value for key, value in added.items() if key != "facts"})
    runs["prompts"].update(data["prompts"])
    return {**runs, **{key: value for key, value in data.items() if key.endswith(("_added", "_failed"))}}


def without_repair(model: dict) -> dict:
    """The model as if the facts vote had not repaired any formula.

    The repair (formalize._fact_formula) gives a formula of an answer its
    missing outer parentheses. A voted fact stays only if the vote without
    the repair (formalize._agreed_facts), on the same saved answers, kept it
    or something that implies it; the links all stay. The questions of
    probe.py ran with all the facts, so this is close to a run without the
    repair, not exactly one. A run without the saved answers of the facts
    vote is left as it is.
    """
    if "fact_samples" not in model:
        return model
    vocab = Vocabulary(model["symbols"])
    old = [vocab.parse(fact["formula"]) for fact in
           formalize_module._agreed_facts(vocab, model["fact_samples"], model.get("samples_asked", SAMPLES),
                                          repair=False)]
    background = [fact for fact in model["background"]
                  if "restates" in fact or "between" in fact
                  or vocab.implies(old, vocab.parse(fact["formula"]))]
    return {**model, "background": background}


def without_renames(model: dict) -> dict:
    """The model as if no link had been asked about with both symbols in view (step 44, probe._renamed).

    A link then stands or falls by the question that shows a situation alone.
    The questions about two outcomes ran on the links left standing, so this
    is close to a run without the second question, not exactly one.
    """
    def as_before(fact: dict) -> dict:
        check = fact.get("check", {})
        if "renames" not in check:
            return fact
        counts = check.get("answers", {})
        total = sum(counts.values())
        confirmed = not total or counts["impossible"] > probe_module.MAJORITY * total
        return {**fact, "check": {**check, "verdict": "confirmed" if confirmed else "rejected"}}

    return {**model, "background": [as_before(fact) for fact in model["background"]]}


def findings_of(run: dict, config: dict) -> tuple[list[dict], list[dict]]:
    """The formal model of one run as a configuration uses it (in a list), and what the solver finds in it."""
    models = run["models"][:1]
    if not config["whole_run"]:  # a run read as one moment: two events in a conflict are doubtful again
        models = [{key: value for key, value in model.items() if key != "situation"} for model in models]
    if not config["renames"]:
        models = [without_renames(model) for model in models]
    if not config["facts"]:
        models = [{**model, "background": []} for model in models]
    if not config["repair"]:
        models = [without_repair(model) for model in models]
    # The facts of probe.outcomes have "between". So do those of probe.conditions and probe.applies, which
    # choose their pairs with the facts of outcomes (again_one): without outcomes they go too.
    if not config["outcomes"]:
        models = [{**model, "background": [fact for fact in model["background"] if "between" not in fact]}
                  for model in models]
    if not config["conditions"]:  # those of probe.conditions also have "about": "conditions"
        models = [{**model, "background": [fact for fact in model["background"] if fact.get("about") != "conditions"]}
                  for model in models]
    if not config["applies"]:  # those of probe.applies have "about": "applies"
        models = [{**model, "background": [fact for fact in model["background"] if fact.get("about") != "applies"]}
                  for model in models]
    if not config["parts"]:  # those of probe.parts have "about": "parts"
        models = [{**model, "background": [fact for fact in model["background"] if fact.get("about") != "parts"]}
                  for model in models]
    # readings=False: only the counts are needed here (see reading_effects).
    findings = analyze(models[0], config["max_group"], questions=config["questions"],
                       link_checks=config["link_checks"], readings=False,
                       every_example=config["every_example"], own_case=config["own_case"],
                       things=config["things"], words=config["words"], ends=config["ends"])
    return models, findings


def kind(name: str) -> str:
    """The version of a spec, from its folder name: clean, direct, overlap, ambiguity, gap ..."""
    return name.rsplit("_", 1)[-1].rstrip("0123456789")


def reported(run: dict, config: dict) -> tuple[set, set]:
    """What one run reports under one configuration.

    Returns (conflicts, ambiguous rules). A conflict is a sorted tuple of rule
    numbers (position in the document), an ambiguous rule is its number.
    """
    models, findings = findings_of(run, config)
    number = {r["id"]: index for index, r in enumerate(models[0]["rules"], start=1)}
    conflicts = {tuple(sorted(number[r] for r in f["rules"])) for f in findings
                 if f["type"] == "conflict" and (config["doubtful"] or not is_doubtful(f))}
    ambiguous = {number[f["rule"]] for f in findings if f["type"] == "ambiguity"}
    return conflicts, ambiguous


def reading_effects(data: dict) -> list[str]:
    """A table: how often does the other reading of a flagged rule change another finding?

    For the default configuration and every run. An ambiguous rule is
    checked with its first reading; checks._try_other_readings tries the
    other one and says what changes. Each flag is counted once, under the
    strongest change: a conflict (one appears or is gone), else a gap (a
    rule then applies in it), else nothing.
    """
    counts = Counter()  # (planted or not, what changes) -> flags
    for run in data["runs"]:
        if "models" not in run:
            continue
        model = run["models"][0]
        number = {rule["id"]: index for index, rule in enumerate(model["rules"], start=1)}
        planted = set(data["specs"][run["spec"]].get("ambiguous", []))
        for finding in analyze(model):
            effect = finding.get("other_reading")
            if effect is not None:
                what = ("conflict" if effect["removes"] or effect["adds"]
                        else "gap" if effect["covers_gaps"] else "nothing")
                counts["planted" if number[finding["rule"]] in planted else "other", what] += 1
    lines = ["| Ambiguity flags | All | The other reading changes a conflict | Only a gap | Nothing |",
             "|---|---|---|---|---|"]
    for who in ("planted", "other"):
        changes = [counts[who, what] for what in ("conflict", "gap", "nothing")]
        lines.append(f"| {who} | {sum(changes)} | " + " | ".join(map(str, changes)) + " |")
    return lines


def gap_scores(data: dict) -> list[str]:
    """A table: are the planted gaps found, and what else is reported as a gap?

    For the default configuration and every run. The gaps are searched over
    all situations, and once for each event (step 26, checks.find_gaps), so
    that the two can be compared on the same runs; the last row leaves out
    the gaps that the assumed facts mark as doubtful.

    A planted gap names a requirement by its number: its other case was
    removed from the spec (make_eval.py, "gap" versions). It counts as found
    when a reported gap is a situation in which the event of that requirement
    happens: the event formalize._read named as its trigger, or an event in its
    condition. The same test on the "covered" requirements of a clean spec
    gives the false alarms: there both cases are covered.
    """
    def events_of(model: dict, vocab: Vocabulary, number: int) -> set:
        """The events requirement `number` (position in the document) reacts to."""
        if number > len(model["rules"]):
            return set()
        return vocab.events_of(model["rules"][number - 1])

    lines = ["| Gap search | Planted gaps found | Clean runs with a gap on a covered event "
             "| Gaps on clean specs, with an event | Gaps on clean specs, all |",
             "|---|---|---|---|---|"]
    # by_event: the search of step 26; aside: leave out the gaps that the
    # assumed facts mark as doubtful (the facts that probe.question rejected not used).
    for label, by_event, aside in (("over all situations (as before step 26)", False, False),
                                   ("once for each event", True, False),
                                   ("once for each event, doubtful set aside", True, True)):
        found = planted = alarms = covered_runs = with_event = on_clean = 0
        for run in data["runs"]:
            if "models" not in run:
                continue
            spec, model = data["specs"][run["spec"]], run["models"][0]
            vocab = Vocabulary(model["symbols"])
            decided = [settled(rule, DEFAULT["questions"]) for rule in model["rules"]]
            facts = {fact["id"]: vocab.parse(fact["formula"]) for fact in model.get("background", [])
                     if fact.get("check", {}).get("verdict") != "rejected"}
            gaps = find_gaps(vocab, [vocab.rule(rule) for rule in decided
                                     if rule.get("status") != "rejected"], by_event, doubt=facts)
            if aside:
                gaps = [gap for gap in gaps if "doubted_by" not in gap]

            def happens_in_a_gap(number: int) -> bool:
                return any(gap["when"].get(event) is True
                           for gap in gaps for event in events_of(model, vocab, number))

            planted += len(spec.get("gaps", []))
            found += sum(happens_in_a_gap(number) for number in spec.get("gaps", []))
            if run["spec"].endswith("_clean"):
                on_clean += len(gaps)
                with_event += sum(any(gap["when"].get(event) is True for event in vocab.events)
                                  for gap in gaps)
                if "covered" in spec:
                    covered_runs += 1
                    alarms += any(happens_in_a_gap(number) for number in spec["covered"])
        lines.append(f"| {label} | {found}/{planted} | {alarms}/{covered_runs} | {with_event} | {on_clean} |")
    return lines


# The configurations under which a change is scored (labels as in CONFIGURATIONS).
CHANGE_CONFIGURATIONS = ("default", "doubtful conflicts set aside",
                         "without the questions about conditions",
                         "without the questions about conditions, doubtful set aside",
                         "without assumed facts and links")
# Those of step 44, for the runs made since (their file says "whole_run").
CHANGE_CONFIGURATIONS_44 = ("a run read as one moment, doubtful set aside",
                            "examples read as rules, doubtful set aside",
                            "links that only rename not asked about, doubtful set aside",
                            "one example of a conflict is enough, doubtful set aside",
                            "an example need not exclude the other rules, doubtful set aside",
                            "without the question whether two rules speak of the same thing, doubtful set aside",
                            "without the question whether two rules clash as they are written, doubtful set aside",
                            "without the question whether one count is a part of another, doubtful set aside",
                            "without the ends of a range, doubtful set aside",
                            "without both of step 59, doubtful set aside",
                            "without the questions whether a rule applies",
                            "without the questions whether a rule applies, doubtful set aside")


def change_run(spec: dict, run: dict, config: dict) -> dict:
    """What one run reports about one change, and what was expected of it.

    Only the findings that involve the change count (change.about_change), as
    in the report of `speccheck --change`. Scenarios are named in expected.json
    by "capability/requirement/scenario"; here they become rule labels.

    Returns sets of rule labels (a conflict is a frozenset of them):
        conflicts, expected     conflicts about the change; those planted
        allowed                 conflicts that are a fair consequence of a planted
                                ambiguity: neither required nor counted against the tool
        left_out                conflicts among the existing rules alone
        old, old_shown          the conflict that the specs had before the change
                                (expected.json "old"); it, if shown as the change's
        gaps                    the gaps about the change (findings)
        gap_found, gap_planted  planted gaps: found, all
        flags, ambiguous        rules of the change flagged as ambiguous; those planted
        unlabelled              rules without a label, and those of them counted as changed
    """
    merged = merged_of(spec)
    label = {f"{s['capability']}/{s['requirement']}/{s['scenario']}": name
             for name, s in merged.scenarios.items() if s["status"] != "removed"}
    # Which rules are the change's is read off the models as the LLM made them.
    # The checks then run without the rules that the change removes.
    changed = [changed_rules(run["models"][0], merged)]
    after = [after_model(run["models"][0], merged)]
    if config["examples"]:  # the rules of the scenarios that are examples are marked
        after = [with_examples(model, merged) for model in after]
    models, findings = findings_of({**run, "models": after}, config)
    mine = [finding for finding in findings if about_change(finding, models, changed)]

    def conflicts(some: list[dict]) -> set:
        return {frozenset(f["rules"]) for f in some
                if f["type"] == "conflict" and (config["doubtful"] or not is_doubtful(f))}

    def pairs(key: str) -> set:
        return {frozenset(label[name] for name in pair) for pair in spec.get(key, [])}

    gaps = [f for f in mine if f["type"] == "gap" and (config["doubtful"] or not is_doubtful(f))]
    vocab, rules = Vocabulary(models[0]["symbols"]), {rule["id"]: rule for rule in models[0]["rules"]}

    def has_gap(name: str) -> bool:
        """Is there a gap about the change in which the event of this scenario happens?"""
        return any(gap["event"] in vocab.events_of(rules[label[name]]) for gap in gaps)

    extra = [rule["id"] for rule in models[0]["rules"] if rule["id"] not in merged.scenarios]
    return {
        "conflicts": conflicts(mine),
        "expected": pairs("conflicts"),
        "allowed": pairs("allowed"),
        "left_out": conflicts(findings) - conflicts(mine),
        "old": pairs("old"),
        "old_shown": pairs("old") & conflicts(mine),
        "gaps": gaps,
        "gap_found": {label[name] for name in spec.get("gaps", []) if has_gap(name)},
        "gap_planted": {label[name] for name in spec.get("gaps", [])},
        "flags": {f["rule"] for f in mine if f["type"] == "ambiguity"},
        "ambiguous": {label[name] for name in spec.get("ambiguous", [])},
        "unlabelled": (extra, [rule for rule in extra if rule in changed[0]]),
    }


def _change_run_job(job: tuple) -> dict:
    return change_run(*job)


def _change_runs(data: dict, ok_runs: list, configs: list) -> dict:
    """change_run of every run under every configuration: {(label of the configuration, index of the run): result}.

    A document of 40 rules takes most of a minute to score, and such a set
    has 45 runs and a dozen configurations (eval29: nine hours one after the
    other). So the runs of a set with documents of 15 rules or more are
    scored in processes side by side; the result is the same.
    """
    jobs = [(data["specs"][run["spec"]], run, config) for _, config in configs for run in ok_runs]
    keys = [(label, index) for label, _ in configs for index in range(len(ok_runs))]
    if max((len(run["models"][0]["rules"]) for run in ok_runs), default=0) < 15:
        return dict(zip(keys, map(_change_run_job, jobs)))
    with ProcessPoolExecutor(max_workers=20) as pool:
        return dict(zip(keys, pool.map(_change_run_job, jobs)))


def change_tables(data: dict) -> str:
    """Score the runs of OpenSpec changes (see change_run); build the Markdown summary.

    A change is "quiet" when nothing may be reported about it: expected.json
    says "nothing" (eval13), or it is the clean version of an older set.
    """
    ok_runs = [run for run in data["runs"] if "models" in run]
    configs = [(label, {**DEFAULT, **change}) for label, change in CONFIGURATIONS
               if label in CHANGE_CONFIGURATIONS or (label in CHANGE_CONFIGURATIONS_44 and "whole_run" in data)]
    kinds = sorted({kind(name) for name, spec in data["specs"].items() if spec.get("conflicts")})
    gap_kinds = sorted({kind(name) for name, spec in data["specs"].items() if spec.get("gaps")})

    def quiet(name: str) -> bool:
        return data["specs"][name].get("nothing", kind(name) == "clean")

    summary = ["| Configuration | Planted conflicts found | " + " | ".join(kinds)
               + " | Quiet changes with a conflict about them | Other conflicts about the change "
                 "| The old conflict, shown as the change's | The old conflict, found and not shown "
                 "| All conflicts among existing rules, not shown |",
               "|---|---|" + "---|" * len(kinds) + "---|---|---|---|---|"]
    gap_rows = ["| Configuration | Planted gaps found | " + " | ".join(gap_kinds)
                + " | Quiet changes with a gap about them | Gaps about the change, all |",
                "|---|---|" + "---|" * len(gap_kinds) + "---|---|"]
    scored = _change_runs(data, ok_runs, configs)
    for label, config in configs:
        found, total = Counter(), Counter()          # planted conflicts, by kind of change
        gap_found, gap_total = Counter(), Counter()  # planted gaps, by kind of change
        alarms = gap_alarms = quiet_runs = other = left_out = all_gaps = old = old_shown = old_left = 0
        for index, run in enumerate(ok_runs):
            result, version = scored[label, index], kind(run["spec"])
            found[version] += len(result["expected"] & result["conflicts"])
            total[version] += len(result["expected"])
            gap_found[version] += len(result["gap_found"])
            gap_total[version] += len(result["gap_planted"])
            extra = result["conflicts"] - result["expected"] - result["allowed"]
            other += len(extra)
            left_out += len(result["left_out"])
            all_gaps += len(result["gaps"])
            old += len(result["old"])
            old_shown += len(result["old_shown"])
            old_left += len(result["old"] & result["left_out"])
            if quiet(run["spec"]):
                quiet_runs += 1
                alarms += bool(extra)
                gap_alarms += bool(result["gaps"])
        summary.append(
            f"| {label} | {sum(found.values())}/{sum(total.values())} | "
            + " | ".join(f"{found[k]}/{total[k]}" for k in kinds)
            + f" | {alarms}/{quiet_runs} | {other} | {old_shown}/{old} | {old_left}/{old} | {left_out} |")
        if "facts" not in dict(CONFIGURATIONS)[label]:  # a gap needs no fact
            gap_rows.append(
                f"| {label.replace('conflicts', 'findings')} "
                f"| {sum(gap_found.values())}/{sum(gap_total.values())} | "
                + " | ".join(f"{gap_found[k]}/{gap_total[k]}" for k in gap_kinds)
                + f" | {gap_alarms}/{quiet_runs} | {all_gaps} |")

    # For the default configuration: ambiguity flags, labels, and every case.
    label, config = configs[0]
    results = {name: [scored[label, index] for index, run in enumerate(ok_runs) if run["spec"] == name]
               for name in data["specs"]}
    every = [result for runs in results.values() for result in runs]
    planted = sum(len(result["ambiguous"]) for result in every)
    extra_runs = sum(bool(result["unlabelled"][0]) for result in every)
    notes = [
        f"- Ambiguity flags on rules of the change: {sum(len(r['flags'] - r['ambiguous']) for r in every)} "
        f"where nothing was planted"
        + (f"; planted ambiguities found: {sum(len(r['flags'] & r['ambiguous']) for r in every)}/{planted}"
           if planted else "") + ".",
        f"- Labels: {len(ok_runs)} of {len(data['runs'])} runs returned every scenario label as a rule id. "
        f"In {extra_runs} of them the read step also made rules without a label "
        f"({sum(len(r['unlabelled'][0]) for r in every)} rules, "
        f"{sum(len(r['unlabelled'][1]) for r in every)} counted as part of the change).",
    ]

    def mean_cost(costs: list) -> str:
        costs = [cost for cost in costs if cost]
        if not costs:
            return "not recorded"
        return ", ".join(f"{sum(cost[key] for cost in costs) / len(costs):,.0f} {what}"
                         for key, what in (("requests", "requests"), ("prompt_tokens", "tokens read"),
                                           ("completion_tokens", "tokens written"))) + f" ({len(costs)} runs)"

    notes.append(f"- What a change cost the LLM, on average: {mean_cost([run.get('cost') for run in ok_runs])}.")

    def names(groups) -> str:
        return ", ".join(sorted("[" + ", ".join(sorted(group, key=lambda r: (len(r), r))) + "]"
                                for group in groups))

    details = ["| Case | Runs | Expected, found in | Other conflicts about the change (rules: runs) "
               "| Gaps about the change | The old conflict, shown as the change's | Conflicts not shown |",
               "|---|---|---|---|---|---|---|"]
    for name, runs in results.items():
        hits, extras = Counter(), Counter()
        for result in runs:
            hits.update(names([group]) for group in result["expected"] & result["conflicts"])
            hits.update(f"gap {rule}" for rule in result["gap_found"])
            extras.update(names([group])
                          for group in result["conflicts"] - result["expected"] - result["allowed"])
        wanted = ([names([group]) for group in runs[0]["expected"]]
                  + [f"gap {rule}" for rule in runs[0]["gap_planted"]]) if runs else []
        details.append(
            f"| {name} | {len(runs)} | "
            + (", ".join(f"{what}: {hits[what]}/{len(runs)}" for what in wanted) or "nothing expected")
            + " | " + (", ".join(f"{what}: {n}" for what, n in sorted(extras.items())) or "none")
            + f" | {sum(len(result['gaps']) for result in runs)}"
            + f" | {sum(len(result['old_shown']) for result in runs)}"
            + f" | {sum(len(result['left_out']) for result in runs)} |")

    return "\n".join([
        *heading(data, "Evaluation of the change check"),
        "Only findings that involve the change count; see change_run in evaluate.py.",
        "",
        "## Conflicts, by configuration",
        "",
        *summary,
        "",
        "## Gaps",
        "",
        *gap_rows,
        "",
        f"## Ambiguities, labels and cost ({label})",
        "",
        *notes,
        "",
        f"## By case ({label})",
        "",
        *details,
    ]) + "\n"


def tables(data: dict) -> str:
    """Score all saved runs; build the Markdown summary.

    Plain specs and OpenSpec changes are scored apart (spec_tables,
    change_tables); a folder may hold both, as specs/ does.
    """
    def part(wanted: bool) -> dict:
        specs = {name: spec for name, spec in data["specs"].items() if ("change" in spec) == wanted}
        return {**data, "specs": specs, "runs": [run for run in data["runs"] if run["spec"] in specs]}

    plain, changes = part(False), part(True)
    return "\n".join(([spec_tables(plain)] if plain["specs"] else [])
                     + ([change_tables(changes)] if changes["specs"] else []))


def heading(data: dict, what: str) -> list[str]:
    """The first lines of a summary: how the runs were made, and how many could be scored."""
    scored = sum("models" in run for run in data["runs"])
    failed = len(data["runs"]) - scored
    # A file without a temperature was made at 0.7. One without "samples" was made with 8 answers, and does
    # not have the time of its round: its tables stay as they were.
    samples = f"{data['samples']} answers per question, " if "samples" in data else ""
    lines = [
        f"# {what} ({data['runs_per_spec']} runs per spec, {samples}"
        f"temperature {data.get('temperature', 0.7)}, model {data['model']}, {data['date']})",
        "",
        f"{len(data['specs'])} specs, {scored} runs scored" + (f", {failed} failed" if failed else "") + ".",
        "",
    ]
    costs = [run["cost"] for run in data["runs"] if run.get("cost")]
    if "seconds" in data and costs:
        mean = {key: sum(cost[key] for cost in costs) / len(costs) for key in costs[0]}
        lines += [f"Asked of the LLM, on average per run: {mean['requests']:,.0f} requests, "
                  f"{mean['prompt_tokens']:,.0f} tokens of prompts and {mean['completion_tokens']:,.0f} tokens "
                  f"of answers. The round took {data['seconds'] / 60:,.0f} minutes, many runs at once on the "
                  "server.", ""]
    return lines


def spec_tables(data: dict) -> str:
    """Score the runs of plain specs under every configuration; build the Markdown summary."""
    def groups(spec: dict, key: str) -> set:
        return {tuple(sorted(group)) for group in spec.get(key, [])}

    ok_runs = [run for run in data["runs"] if "models" in run]
    summary = [
        "| Configuration | Planted conflicts found | direct | overlap "
        "| Clean runs with a false alarm | Unexpected conflicts | Planted ambiguities found "
        "| Ambiguity flags on clean specs | Other ambiguity flags |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for label, change in CONFIGURATIONS:
        config = {**DEFAULT, **change}
        found, total = Counter(), Counter()   # planted conflicts, by kind of spec
        false_alarm_runs = clean_runs = unexpected = 0
        ambiguity_found = ambiguity_total = clean_flags = other_flags = 0
        for run in ok_runs:
            spec = data["specs"][run["spec"]]
            expected, allowed = groups(spec, "conflicts"), groups(spec, "allowed")
            conflicts, ambiguous = reported(run, config)
            found[kind(run["spec"])] += len(expected & conflicts)
            total[kind(run["spec"])] += len(expected)
            extra = conflicts - expected - allowed
            unexpected += len(extra)
            wanted = set(spec.get("ambiguous", []))
            ambiguity_found += len(wanted & ambiguous)
            ambiguity_total += len(wanted)
            other_flags += len(ambiguous - wanted)
            if kind(run["spec"]) == "clean":
                clean_runs += 1
                false_alarm_runs += bool(extra)
                clean_flags += len(ambiguous)
        summary.append(
            f"| {label} | {sum(found.values())}/{sum(total.values())} "
            f"| {found['direct']}/{total['direct']} | {found['overlap']}/{total['overlap']} "
            f"| {false_alarm_runs}/{clean_runs} | {unexpected} "
            f"| {ambiguity_found}/{ambiguity_total} | {clean_flags} | {other_flags} |")

    # Per spec, for the default configuration: what was expected, what came out.
    details = ["| Spec | Runs | Expected conflicts found | Unexpected conflicts (rules: runs) "
               "| Ambiguity flags (rule: runs) |",
               "|---|---|---|---|---|"]
    label, change = CONFIGURATIONS[0]
    config = {**DEFAULT, **change}
    for name, spec in data["specs"].items():
        runs = [run for run in ok_runs if run["spec"] == name]
        expected, allowed = groups(spec, "conflicts"), groups(spec, "allowed")
        hits, extras, flags = Counter(), Counter(), Counter()
        for run in runs:
            conflicts, ambiguous = reported(run, config)
            hits.update(expected & conflicts)
            extras.update(conflicts - expected - allowed)
            flags.update(ambiguous)
        wanted = set(spec.get("ambiguous", []))
        details.append(
            f"| {name} | {len(runs)} | "
            + (", ".join(f"{list(c)}: {hits[c]}/{len(runs)}" for c in sorted(expected)) or "none expected")
            + " | " + (", ".join(f"{list(c)}: {n}" for c, n in sorted(extras.items())) or "none")
            + " | " + (", ".join(f"{r}{' (planted)' if r in wanted else ''}: {n}"
                                 for r, n in sorted(flags.items())) or "none") + " |")

    # Planted ambiguities found by kind (boundary, and/or, only, if), for the
    # configurations that change how ambiguity is decided. Needs the "kind"
    # that make_eval.py writes into expected.json (eval3 on).
    kinds = sorted({spec["kind"] for spec in data["specs"].values() if "kind" in spec})
    by_kind = ["| Configuration | " + " | ".join(kinds) + " |", "|---|" + "---|" * len(kinds)]
    for label_k, change in CONFIGURATIONS:
        config = {**DEFAULT, **change}
        if change and ("questions" not in change or "doubtful" in change):
            continue  # the same ambiguity findings as another row
        found, total = Counter(), Counter()
        for run in ok_runs:
            spec = data["specs"][run["spec"]]
            if "kind" in spec:
                _, ambiguous = reported(run, config)
                found[spec["kind"]] += len(set(spec["ambiguous"]) & ambiguous)
                total[spec["kind"]] += len(spec["ambiguous"])
        by_kind.append(f"| {label_k} | " + " | ".join(f"{found[k]}/{total[k]}" for k in kinds) + " |")

    return "\n".join([
        *heading(data, "Evaluation"),
        "## By configuration",
        "",
        *summary,
        "",
        *(["## Planted ambiguities found, by kind", "", *by_kind, ""] if kinds else []),
        f"## Ambiguity flags and the other reading ({label})",
        "",
        *reading_effects(data),
        "",
        f"## Gaps ({label})",
        "",
        *gap_scores(data),
        "",
        f"## By spec ({label})",
        "",
        *details,
    ]) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--base-url", help="ask the LLM at this OpenAI-compatible server")
    parser.add_argument("--specs", type=Path, default=Path("experiments/sets/eval7"), help="folder with one sub-folder per spec")
    parser.add_argument("--runs", type=int, default=3, help="repetitions per spec")
    parser.add_argument("--samples", type=int, default=SAMPLES,
                        help="answers drawn per rule, fact list, link and question (default 8)")
    parser.add_argument("--temperature", type=float, default=0.7,
                        help="variety of those answers")
    parser.add_argument("--name", default="evaluation", help="output name: experiments/results/<name>.json and .md")
    parser.add_argument("--rescore", type=Path, help="score the runs saved in this .json again (no LLM)")
    parser.add_argument("--outcomes-base-url", help="with --rescore: add the questions about pairs of outcomes, "
                                                    "asked at this server, and save the runs under --name")
    parser.add_argument("--conditions-base-url", help="with --rescore: add the questions about the conditions of two "
                                                      "rules that clash, asked at this server, and save them under --name")
    parser.add_argument("--applies-base-url", help="with --rescore: add the questions whether what one rule demands "
                                                   "makes another rule apply, asked at this server, under --name")
    parser.add_argument("--things-base-url", help="with --rescore: add the question whether two rules that clash "
                                                  "speak of the same thing, asked at this server, under --name")
    parser.add_argument("--words-base-url", help="with --rescore: add the question whether two rules that clash "
                                                 "do so as they are written, asked at this server, under --name")
    parser.add_argument("--outcomes-again-base-url",
                        help="with --rescore: on runs that have them, ask the questions about two outcomes again, and "
                             "after them those about two conditions and whether a rule applies; save them under --name")
    parser.add_argument("--whole-run", action="store_true",
                        help="the rules are about whole runs of the system (speccheck --whole-run)")
    parser.add_argument("--examples", metavar="PATTERN",
                        help="OpenSpec changes: the scenarios whose text matches are examples (speccheck --examples)")
    args = parser.parse_args()

    if args.rescore:
        raw_file = args.rescore
        data = load(raw_file)
        for what, base_url in (("outcomes", args.outcomes_base_url), ("conditions", args.conditions_base_url),
                               ("applies", args.applies_base_url), ("again", args.outcomes_again_base_url),
                               ("things", args.things_base_url), ("words", args.words_base_url)):
            if base_url:
                add_outcomes(data, base_url, what)
                raw_file = Path("experiments/results") / f"{args.name}.json"  # the old file stays as it is
                raw_file.write_text(json.dumps(additions(data, args.rescore, what), indent=1, ensure_ascii=False) + "\n",
                                    encoding="utf-8")
    elif args.base_url:
        raw_file = Path("experiments/results") / f"{args.name}.json"
        data = collect(args.base_url, args.specs, args.runs, args.temperature, args.whole_run, args.examples,
                       args.samples)
        raw_file.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    else:
        parser.error("give --base-url (to run the evaluation) or --rescore (to score saved runs)")

    report = tables(data)
    raw_file.with_suffix(".md").write_text(report, encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
