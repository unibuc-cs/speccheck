"""Run the three stages on one spec file, or on an OpenSpec change, and write the results.

    python -m speccheck SPEC.md --base-url http://localhost:18200/v1
    python -m speccheck --change openspec/changes/NAME --base-url http://localhost:18200/v1

These files go next to the spec (or into --out):

    formal.json      stage 1: the spec as logic: symbols, assumed facts, rules  (formalize.py)
    findings.json    stage 2: what the solver proved, with its wording          (checks.py)
    report.md        stage 3: the same, in plain language                       (explain.py)
    usage.json       what the check asked of the model: requests, the tokens of their prompts
                     and of the answers, and the seconds it took (stderr gets all but the seconds)
    merged.md        with --change: the specs with the change applied           (change.py)
    code_rules.json  with --catalog: what was asked and found for every rule of the change
                     against the code                                           (code_check.py)
    refined.md       with --review: the rules with the notes of the LLM's review (refine.py)

`_parser` says what each option does (python -m speccheck --help), and commands.md says it
again, with a command to copy. Without --base-url no LLM is asked: that needs --formal,
and the report then holds the proven facts without wording, and no scenarios.

A project whose specs have more than 100 scenarios (change.PART_LIMIT) is too large for one
document, so its change is checked in parts (change.parts). The documents and formal models
of the parts go into parts/ (merged_01.md, formal_01.json, ...), the parts are formalized
at the same time, the solver takes --jobs of them at a time, and one report is written.
That doesn't work with --review, and no scenarios are looked for.
"""

import argparse
import glob
import json
import re
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import NamedTuple

from .change import (Merged, about_change, after_model, changed_rules, combine_parts, merge, parts, report_lines,
                     with_examples)
from .checks import analyze, find_scenarios
from .code_check import against, capabilities, change_text, new_names
from .explain import explain, judge, render
from .formalize import formalize
from .llm import LLM
from .refine import confirm, refine, refined_text


class _UsageError(Exception):
    """Options that don't go together, or files that don't fit them; `main` reports it as argparse would."""


class _Document(NamedTuple):
    """What one run checks, and where its files go."""

    text: str              # the document: a spec file, or the specs of a project with a change applied
    title: str
    out: Path              # the output folder
    merged: Merged | None  # for a change: the document with its labelled scenarios (change.merge)
    groups: list[set]      # for a change: the spec files of each document it's checked in (change.parts)
    pieces: list[Merged]   # a project too large for one document: the document of each part


def main() -> None:
    """Run the `speccheck` command: read the options, run the stages, and write the files listed at the top."""
    parser = _parser()
    args = parser.parse_args()
    began = time.time()
    try:
        _run(args, began)
    except _UsageError as refused:
        parser.error(str(refused))


def _parser() -> argparse.ArgumentParser:
    """Return the parser of the command's options."""
    parser = argparse.ArgumentParser(prog="speccheck", description="Check a requirements spec for conflicts, gaps and ambiguities.")
    parser.add_argument("spec", type=Path, nargs="?", help="the requirements document (Markdown or plain text)")
    parser.add_argument("--change", type=Path, help="an OpenSpec change folder (openspec/changes/NAME) to check against the specs that exist")
    parser.add_argument("--base-url", help="OpenAI-compatible server, e.g. http://localhost:18200/v1")
    parser.add_argument("--model", help="model name (default: the model the server offers)")
    parser.add_argument("--reasoning", metavar="EFFORT",
                        help="how much the model is to think before each answer: none, low, medium, high "
                             "(default: nothing is said to a local server, none to a hosted model of OpenAI)")
    parser.add_argument("--samples", type=int, default=8,
                        help="answers drawn each time the model is asked something that is counted: the "
                             "translations of a rule, the domain facts, each question about the rules and "
                             "about the code (default 8)")
    parser.add_argument("--temperature", type=float, default=0.7, help="variety of those answers")
    parser.add_argument("--formal", type=Path, nargs="+", help="reuse these formal model files instead of asking the LLM")
    parser.add_argument("--out", type=Path, help="output folder (default: the spec's folder)")
    parser.add_argument("--review", action="store_true", help="also let the LLM review the text (off by default)")
    parser.add_argument("--whole-run", action="store_true",
                        help="the rules are about a whole run of the system, in which several things happen "
                             "(an agent that calls tools), not about one moment")
    parser.add_argument("--examples", metavar="PATTERN",
                        help="with --change: a scenario whose text matches this regular expression is one "
                             "concrete case, not a rule; a conflict in a situation that says more than the "
                             "example does is marked doubtful")
    parser.add_argument("--against", metavar="PATTERN",
                        help="with --change: check it only against the spec files whose name matches (billing-*), "
                             "besides the files it touches")
    parser.add_argument("--jobs", type=int, default=4, metavar="N",
                        help="for a project checked in parts: how many parts the solver takes at the same time "
                             "(default 4). Not more than the machine has processors, and a long part can take "
                             "2 GB of memory there")
    parser.add_argument("--catalog", type=Path, metavar="FILE",
                        help="with --change: the catalog of the project's code (names, connections, facts; see "
                             "speccheck/catalog.py). Each rule of the change is then also held against the code: "
                             "does it demand what the code, as it is, does not allow?")
    return parser


def _run(args: argparse.Namespace, began: float) -> None:
    """Run the stages of one run of the command, in their order."""
    document = _document(args)
    merged, out = document.merged, document.out
    llm = LLM(args.base_url, args.model, args.reasoning) if args.base_url else None
    if args.review and not llm:
        raise _UsageError("--review needs the LLM: give --base-url")
    # The rules of the change: probe.py asks about their pairs first, and some
    # questions only about theirs.
    first = {label for label, scenario in merged.scenarios.items()
             if scenario["status"] in ("added", "modified")} if merged else None

    models = _models(args, document, llm, first)  # stage 1: text -> logic

    # A large project: the parts that couldn't be formalized are left out, and
    # the report names them.
    pieces, failed = document.pieces, []
    if pieces:
        common = set.intersection(*document.groups)
        names = [", ".join(sorted(group - common)) for group in document.groups]
        failed = [f"`{name}` ({model['error']})" for name, model in zip(names, models) if "error" in model]
        pieces = [piece for piece, model in zip(pieces, models) if "error" not in model]
        models = [model for model in models if "error" not in model]
        if not models:
            sys.exit("speccheck: no part could be formalized: " + "; ".join(failed))

    # A change: which rules it added or modified, and the formal model without the
    # rules it removes (they stay in formal.json, and go under "removed_rules" in
    # `models`). The rules of the scenarios that are examples (--examples) are marked.
    changed = []
    if merged:
        documents = pieces or [merged] * len(models)
        changed = [changed_rules(model, piece) for model, piece in zip(models, documents)]
        models = [with_examples(after_model(model, piece), piece) for model, piece in zip(models, documents)]

    # Stage 2: logic -> findings; with --catalog, also each rule of the change against the code.
    findings, scenarios, others = _findings(models, changed, bool(pieces), of_change=bool(merged), jobs=args.jobs)
    if args.catalog:
        findings += _against_the_code(args, llm, models, changed, out)

    # Stage 3: findings -> plain language, skipped without an LLM. The defects
    # are all worded; of the scenarios, only the surprising ones stay.
    if llm:
        findings = explain(llm, findings, models) + judge(llm, scenarios, models, document.text)

    # Optional review (--review): the LLM reads the text itself. Its notes use
    # the rule ids of the formal model, and each contradiction it names is
    # compared with the conflicts the solver proved.
    if args.review:
        notes = confirm(refine(llm, document.text, models[0]["rules"]), findings)
        findings += notes
        (out / "refined.md").write_text(refined_text(models[0]["rules"], notes, document.title), encoding="utf-8")
    _save(out / "findings.json", findings + others)

    note, rules_table = (report_lines(merged, set().union(*changed) if pieces else changed[0], len(others))
                         if merged else ([], []))
    if pieces:
        note += ["", f"The specs have {len(merged.scenarios)} scenarios with this change, too many for one "
                     f"document. The change was checked in {len(pieces)} parts: the spec files it touches, next "
                     "to one other spec file at a time. A finding among the rules of the change says in how many "
                     "parts it was found. A conflict that needs rules of three spec files is not found this way."]
        if failed:
            note += ["", f"{len(failed)} part(s) could not be formalized, so the change was not checked "
                         f"against: {'; '.join(failed)}."]
    report = (render(findings, models, document.title, note, parts=bool(pieces))
              + "".join(f"{line}\n" for line in rules_table))
    (out / "report.md").write_text(report, encoding="utf-8")
    if llm:
        _save(out / "usage.json", {**llm.usage, "seconds": round(time.time() - began)})
        print(f"speccheck: {llm.usage['requests']:,} requests to the model, {llm.usage['prompt_tokens']:,} tokens "
              f"of prompts and {llm.usage['completion_tokens']:,} tokens of answers", file=sys.stderr)
    sys.stdout.reconfigure(encoding="utf-8")  # Windows consoles default to a legacy encoding
    print(report)


def _document(args: argparse.Namespace) -> _Document:
    """Return what's checked, as the options say.

    Make the output folder, and for a change, write merged.md into it.
    """
    if bool(args.spec) == bool(args.change):
        raise _UsageError("give a spec file, or --change with an OpenSpec change folder")
    if (args.examples or args.against) and not args.change:
        raise _UsageError("--examples and --against go with --change")
    if args.catalog and not (args.change and args.base_url):
        raise _UsageError("--catalog goes with --change, and it needs the LLM: give --base-url")
    merged, groups, pieces = None, [], []
    if args.change:
        try:
            re.compile(args.examples or "")
        except re.error as error:
            raise _UsageError(f"--examples: '{args.examples}' is not a regular expression ({error})") from None
        # The specs with the change applied, as one document with labelled scenarios.
        groups = parts(args.change, args.against)
        merged = merge(args.change, examples=args.examples, only=set().union(*groups))
        if len(groups) > 1:
            if args.review:
                raise _UsageError(f"the specs have {len(merged.scenarios)} scenarios, so the change is checked in "
                               f"{len(groups)} parts: not with --review")
            pieces = [merge(args.change, only=group, examples=args.examples) for group in groups]
        text, title, out = merged.text, args.change.name, args.out or args.change
    else:
        text = args.spec.read_text(encoding="utf-8")
        title = args.spec.parent.name or args.spec.stem
        out = args.out or args.spec.parent
    out.mkdir(parents=True, exist_ok=True)
    if merged:
        (out / "merged.md").write_text(text, encoding="utf-8")
    return _Document(text, title, out, merged, groups, pieces)


def _models(args: argparse.Namespace, document: _Document, llm: LLM | None, first: set | None) -> list[dict]:
    """Run stage 1, text -> logic: ask the LLM, or load saved results.

    Return one formal model, or one for each part of a large project; a part that
    couldn't be formalized is {"error": the reason}.
    """
    merged, pieces, out = document.merged, document.pieces, document.out
    if args.formal:
        # A pattern is expanded here, because not every shell does it.
        files = [name for given in map(str, args.formal)
                 for name in (sorted(glob.glob(given)) if any(mark in given for mark in "*?[") else [given])]
        if not files:
            raise _UsageError(f"--formal: no file matches {' '.join(map(str, args.formal))}")
        models = [json.loads(Path(name).read_text(encoding="utf-8")) for name in files]
        if not merged:
            return models[:1]
        # Each document takes the saved models that hold its rules (a
        # saved part that failed holds none). So the models of all the
        # parts can be given, whatever --against selects this time.
        saved = [(model, {rule["id"] for rule in model.get("rules", [])}) for model in models]

        def of(piece: Merged) -> list[dict]:
            return [model for model, ids in saved if ids and ids.issuperset(piece.scenarios)]

        if pieces:
            return [(of(piece) or [{"error": "no saved formal model of this part was given"}])[0] for piece in pieces]
        if not of(merged):
            raise _UsageError("--formal: none of the saved formal models holds the rules of this document")
        return of(merged)[:1]
    if llm and pieces:
        (out / "parts").mkdir(exist_ok=True)
        print(f"speccheck: {len(merged.scenarios)} scenarios, too many for one document; "
              f"checking the change in {len(pieces)} parts", file=sys.stderr)
        jobs = [(args.base_url, llm.model, args.reasoning, piece, args.samples, args.temperature, args.whole_run, first)
                for piece in pieces]
        models = []
        with ProcessPoolExecutor(max_workers=min(len(pieces), 32)) as pool:
            for number, (model, usage) in enumerate(pool.map(_formalize_part, jobs), start=1):
                _add(llm.usage, usage)  # each part asked the model on a connection of its own
                print(f"speccheck: part {number} of {len(pieces)} "
                      + ("could not be formalized" if "error" in model else "formalized"), file=sys.stderr)
                (out / "parts" / f"merged_{number:02}.md").write_text(pieces[number - 1].text, encoding="utf-8")
                _save(out / "parts" / f"formal_{number:02}.json", model)
                models.append(model)
        return models
    if llm:
        model = formalize(llm, document.text, args.samples, args.temperature, whole_run=args.whole_run, first=first)
        _save(out / "formal.json", model)
        return [model]
    raise _UsageError("give --base-url (to formalize with the LLM) or --formal (to reuse a formal.json)")


def _findings(models: list[dict], changed: list[set], in_parts: bool, of_change: bool,
              jobs: int) -> tuple[list, list, list]:
    """Run stage 2, logic -> findings, with Z3 only.

    Return the findings, the scenarios, and the findings among the older rules.
    """
    # For a project in parts, each part is checked by itself, `jobs` of them at
    # the same time, and combine_parts merges the results; no scenarios are
    # looked for: a scenario is a consequence of a whole document.
    if in_parts:
        findings, scenarios = combine_parts(_analyze_parts(models, jobs), models, changed), []
    else:
        findings, scenarios = analyze(models[0]), find_scenarios(models[0])
    # A change: only the findings that involve one of its rules go on to stage
    # 3. `others` are those among the requirements that existed before.
    others = []
    if of_change:
        for finding in findings + scenarios:
            finding["about_change"] = about_change(finding, models, changed)
        others = [finding for finding in findings if not finding["about_change"]]
        findings = [finding for finding in findings if finding["about_change"]]
        scenarios = [scenario for scenario in scenarios if scenario["about_change"]]
    return findings, scenarios, others


def _analyze_parts(models: list[dict], jobs: int) -> list[list[dict]]:
    """Return the findings of each part of a large project, with `jobs` parts in the solver at the same time."""
    at_once = min(jobs, len(models), 61)  # 61 is the most processes that a pool takes on Windows
    if at_once < 2:
        return [analyze(model) for model in models]
    with ProcessPoolExecutor(max_workers=at_once) as pool:
        return list(pool.map(analyze, models))


def _against_the_code(args: argparse.Namespace, llm: LLM, models: list[dict], changed: list[set],
                      out: Path) -> list[dict]:
    """Hold each rule of a change against the code, with the code's catalog (code_check.py).

    What was asked and found for every rule goes into code_rules.json.
    """
    catalog = json.loads(args.catalog.read_text(encoding="utf-8"))
    findings = against(llm, models, changed, catalog, change_text(args.change), args.samples, args.temperature,
                       new_names(args.change, catalog), capabilities(args.change))
    for finding in findings:
        finding["about_change"] = True
    _save(out / "code_rules.json", {"alters": models[0]["code_alters"],
                                    "not_altered": models[0]["code_not_altered"],
                                    "gives": models[0]["code_gives"],
                                    "rules": [model["code_rules"] for model in models]})
    return findings


def _formalize_part(job: tuple) -> tuple[dict, dict]:
    """Formalize the document of one part of a large project, in a worker process.

    `job` holds the arguments in the order they're unpacked below; `piece` is the part's
    document (a Merged), and `first` the rules of the change. Return the formal model,
    or {"error": the reason} when two tries failed, and what the part asked of the model
    over both tries (LLM.usage).
    """
    base_url, model_name, reasoning, piece, samples, temperature, whole_run, first = job
    reason, spent = "", {}
    for _ in range(2):
        llm = None
        try:
            llm = LLM(base_url, model_name, reasoning)
            model = formalize(llm, piece.text, samples, temperature, whole_run=whole_run, first=first)
            changed_rules(model, piece)  # raises if a scenario label didn't come back
            # A rule without a label could have the id that a scenario of another part has as its label.
            unlabelled = [rule["id"] for rule in model["rules"] if rule["id"] not in piece.scenarios]
            if unlabelled:
                raise ValueError(f"the read step made rules without a scenario label ({', '.join(unlabelled)})")
            return model, _add(spent, llm.usage)
        except Exception as error:  # one part must not stop the others
            reason = str(error)
            if llm:
                _add(spent, llm.usage)
    return {"error": reason}, spent


def _add(total: dict, usage: dict) -> dict:
    """Add what one connection asked of the model (LLM.usage) to `total`, in place, and return `total`."""
    for key, value in usage.items():
        total[key] = total.get(key, 0) + value
    return total


def _save(path: Path, data) -> None:
    """Write a JSON file that's pleasant to read and to diff."""
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
