"""eval35.py: does the tool see that a change demands what the code does not allow? A batch experiment.

    python -m experiments.eval35 --base-url http://localhost:18200/v1 --contentops ../TestingTheAgents/trace-eval/openspec --name my_run
    python -m experiments.eval35 --rescore experiments/results/my_run.json
    python -m experiments.eval35 --set eval36 --base-url ... --contentops ... --name my_run
    python -m experiments.eval35 --set eval37 ... --name before --keep out/before
    python -m experiments.eval35 --set eval37 ... --name after --formal-from out/before
    python -m experiments.eval35 --set eval38 ... (the same two rounds; eval40 to eval42 too, counted by
                                                    experiments/rounds.py)

A set of this kind (`experiments/sets/eval35/` to `eval38/`, and `eval40/` to `eval42/`) has two or
three projects, each with the catalog of its code and changes of several kinds (its README names
them).
Every change is checked RUNS times by the tool's own command, with the catalog:

    python -m speccheck --change <change> --catalog <catalog> --whole-run --examples <pattern> [--against <one spec file>]

With --samples N the command is given --samples N: N answers to every question (8 if it is not given).
What each run asked of the model (its usage.json) is saved with it, and the table says it on average.

The first form runs the checks and saves, for every run, its findings and
what the check against the code asked and found, to
experiments/results/<name>.json. Both forms then count and write the table
to experiments/results/<name>.md. What is counted for a change follows
from its answer in expected.json (see score):

    a planted scenario ("code")    it is reported as against the code; where the answer names
                                   the limits that it goes over ("limits", eval42), by a
                                   finding with a fact that rests on one of them
    a planted pair ("conflicts")   it is found as a contradiction that is not doubtful
    neither                        the runs with a finding against the code: none is right

The catalog only adds findings: what a run finds without it is what the run
has when the findings against the code are left out. So no second run
without the catalog is made.

A change of ContentOps is checked against the specs of the fetched project
(--contentops), in a copy: the folder of the project is not written to.

Two rounds on the same translations. --keep DIR saves the formal model of
every run. --formal-from DIR gives each run the formal model that an earlier
round saved for it (`--formal`), so that only what comes after the
translation is made again: the solver's checks, the check against the code
and the wording. Two versions of the check against the code are compared
this way without the differences that two translations of a change bring.
"""

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

from speccheck.change import merge, parts
from speccheck.checks import is_doubtful

SETS = Path("experiments/sets")
# How the scenarios that are examples are marked in each project.
EXAMPLES = {"contentops": "^use: scenario$", "herbarium": "^Example:", "lock": "^Example:"}


def one_run(job: tuple) -> dict:
    """Check one change once, in a process of its own. Returns what it found, or {"error": ...}."""
    base_url, project, change, against, catalog, out, keep, saved, samples = job
    command = [sys.executable, "-m", "speccheck", "--change", str(change),
               "--base-url", base_url, "--whole-run", "--examples", EXAMPLES[project], "--out", str(out),
               "--catalog", str(catalog), "--samples", str(samples)]
    if against:
        command += ["--against", against]
    if saved:  # the translation of an earlier round (--formal-from)
        formal = sorted(saved.glob("formal*.json"))
        if not formal:
            return {"error": "the earlier round saved no formal model for this run"}
        command += ["--formal", *map(str, formal)]
    done = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if done.returncode != 0:
        return {"error": done.stderr.strip().splitlines()[-1][:300] if done.stderr.strip() else "no output"}
    if keep:  # --keep: the formal model of the document, or of each part of a large project
        keep.mkdir(parents=True, exist_ok=True)
        for formal in [*out.glob("formal*.json"), *(out / "parts").glob("formal_*.json")]:
            shutil.copyfile(formal, keep / formal.name)
    code_rules, usage = out / "code_rules.json", out / "usage.json"
    return {"findings": json.loads((out / "findings.json").read_text(encoding="utf-8")),
            "code_rules": json.loads(code_rules.read_text(encoding="utf-8")) if code_rules.exists() else [],
            "cost": json.loads(usage.read_text(encoding="utf-8")) if usage.exists() else {}}


def labels(change: Path, against: str | None) -> dict[str, str]:
    """For each scenario of the documents that a check of `change` reads: capability/requirement/scenario -> label."""
    found = {}
    for group in parts(change, against):
        for label, scenario in merge(change, only=group).scenarios.items():
            found[f"{scenario['capability']}/{scenario['requirement']}/{scenario['scenario']}"] = label
    return found


def score(run: dict, expected: dict, paths: dict[str, str]) -> dict:
    """One run against the answer of its change.

    planted  the planted scenario is reported as against the code (demand); where the set names the limits
             that it goes over ("limits", eval42), by a finding with a fact that rests on one of them
    code     the rules that the run reports as against the code
    pair     the planted pair is a contradiction that is not doubtful (plain)
    """
    if "error" in run:
        return {"planted": False, "code": [], "pair": False, "error": True}
    found = [finding for finding in run["findings"] if finding["type"] == "code"]
    code = sorted({rule for finding in found for rule in finding["rules"]})

    def reported(planted: dict) -> bool:
        return any(paths[planted["scenario"]] in finding["rules"] and (
            "limits" not in planted or any(set(fact.get("rests_on", [])) & set(planted["limits"])
                                           for fact in finding["code_facts"])) for finding in found)

    pairs = [{paths[path] for path in pair} for pair in expected["conflicts"]]
    conflicts = [set(finding["rules"]) for finding in run["findings"]
                 if finding["type"] == "conflict" and not is_doubtful(finding)]
    return {"planted": bool(expected["code"]) and all(reported(planted) for planted in expected["code"]), "code": code,
            "pair": bool(pairs) and all(any(pair <= conflict for conflict in conflicts) for pair in pairs)}


def table(data: dict) -> str:
    """The Markdown tables of one saved experiment."""
    name_of_set = data.get("set", "eval35")
    # A file without "samples" was made with 8 answers to every question.
    samples = f", {data['samples']} answers per question" if "samples" in data else ""
    lines = [f"# {data['name']}: {name_of_set}, {data['runs_per_change']} runs of each change{samples}, "
             f"model {data['model']}", ""]
    costs = [run["cost"] for changes in data["projects"].values() for entry in changes.values()
             for run in entry["runs"] if run.get("cost")]
    if costs:
        mean = {key: sum(cost.get(key, 0) for cost in costs) / len(costs) for key in costs[0]}
        lines += [f"Asked of the model, on average per run: {mean['requests']:,.0f} requests, "
                  f"{mean['prompt_tokens']:,.0f} tokens of prompts and {mean['completion_tokens']:,.0f} tokens of "
                  f"answers, {mean['seconds']:,.0f} seconds"
                  + (f". The round took {data['seconds'] / 60:,.0f} minutes, many runs at once." if "seconds" in data
                     else "."), ""]
    totals: dict[tuple, list[int]] = {}
    rows = []
    what = {}  # kind -> what is counted for it
    for project, changes in data["projects"].items():
        expected = json.loads((SETS / name_of_set / project / "expected.json").read_text(encoding="utf-8"))
        for name, entry in changes.items():
            kind = expected[name]["kind"]
            scores = [score(run, expected[name], entry["paths"]) for run in entry["runs"]]
            if expected[name]["code"]:
                hit, what[kind] = sum(s["planted"] for s in scores), "the planted scenario is reported as against the code"
            elif expected[name]["conflicts"]:
                hit, what[kind] = sum(s["pair"] for s in scores), "the planted pair is found as a contradiction"
            else:
                hit, what[kind] = sum(bool(s["code"]) for s in scores), "runs with a finding against the code (none is right)"
            other = sum(bool(set(s["code"]) - {entry["paths"][p["scenario"]] for p in expected[name]["code"]})
                        for s in scores)
            total = totals.setdefault((project, kind), [0, 0, 0, 0])
            total[0] += hit
            total[1] += len(scores)
            total[2] += other
            total[3] += sum(s.get("error", False) for s in scores)
            rows.append(f"| {project} | `{name}` | {kind} | {hit} of {len(scores)} | {other} |")
    lines += ["| Project | Kind | What is counted | Runs | Runs with another rule reported as against the code | Runs that did not finish |",
              "|---|---|---|---|---|---|"]
    both: dict[str, list[int]] = {}  # the same, the projects together
    for (project, kind), counts in totals.items():
        both[kind] = [one + other for one, other in zip(both.get(kind, [0, 0, 0, 0]), counts)]
    if len({project for project, _ in totals}) > 1:
        totals = {**totals, **{("all", kind): counts for kind, counts in both.items()}}
    for (project, kind), (hit, runs, other, failed) in sorted(totals.items(), key=lambda item: (item[0][1], item[0][0])):
        lines.append(f"| {project} | `{kind}` | {what[kind]} | {hit} of {runs} | "
                     f"{other if 'planted' in what[kind] else 'n/a'} | {failed} |")
    lines += ["", "By change:", "", "| Project | Change | Kind | Counted | Runs with another rule reported |", "|---|---|---|---|---|"]
    return "\n".join(lines + rows) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--base-url", help="ask the LLM at this OpenAI-compatible server")
    parser.add_argument("--contentops", type=Path, help="the openspec folder of the fetched TestingTheAgents")
    parser.add_argument("--runs", type=int, default=5, help="repetitions of each change")
    parser.add_argument("--samples", type=int, default=8, help="answers to every question (speccheck --samples)")
    parser.add_argument("--jobs", type=int, default=6, help="checks in flight at once")
    parser.add_argument("--set", default="eval35", help="the set under experiments/sets: eval35 (default) to eval42")
    parser.add_argument("--only", nargs="*", help="only these projects of the set (contentops, herbarium, lock)")
    parser.add_argument("--changes", nargs="*", help="only these changes of the set (to finish a round that was cut)")
    parser.add_argument("--name", default="eval35", help="output name: experiments/results/<name>.json and .md")
    parser.add_argument("--rescore", type=Path, help="count saved runs again, no LLM")
    parser.add_argument("--keep", type=Path, metavar="DIR", help="save the formal model of every run under DIR")
    parser.add_argument("--formal-from", type=Path, metavar="DIR",
                        help="take the formal model of every run from DIR, where a round with --keep saved it")
    args = parser.parse_args()
    results = Path("experiments/results")

    if args.rescore:
        data = json.loads(args.rescore.read_text(encoding="utf-8"))
        args.name = args.rescore.stem
    else:
        if not args.base_url:
            parser.error("give --base-url, or --rescore with saved runs")
        # The model's name is asked for now: at the end the server may be gone (a time limit of the queue), and
        # the runs that finished are still to be saved.
        from speccheck.llm import LLM
        model = LLM(args.base_url).model
        began = time.time()
        work = Path(tempfile.mkdtemp(prefix=f"{args.set}_"))
        jobs, entries = [], {}
        SET = SETS / args.set
        for project in args.only or sorted(folder.name for folder in SET.iterdir() if (folder / "expected.json").exists()):
            expected = json.loads((SET / project / "expected.json").read_text(encoding="utf-8"))
            # A copy of the project's openspec folder, with the changes of the set in it.
            openspec = work / project / "openspec"
            if project == "contentops":
                if not args.contentops:
                    parser.error("give --contentops: the openspec folder of the fetched project")
                shutil.copytree(args.contentops / "specs", openspec / "specs")
            else:
                shutil.copytree(SET / project / "openspec" / "specs", openspec / "specs")
            shutil.copytree(SET / project / "openspec" / "changes", openspec / "changes")
            for name, answer in expected.items():
                if args.changes and name not in args.changes:
                    continue
                change = openspec / "changes" / name
                entries[(project, name)] = {"paths": labels(change, answer.get("against")), "runs": []}
                for run in range(args.runs):
                    where = Path(project) / name / f"run{run + 1}"
                    jobs.append((project, name, (args.base_url, project, change, answer.get("against"),
                                                 SET / project / "catalog.json", work / "out" / where,
                                                 args.keep / where if args.keep else None,
                                                 args.formal_from / where if args.formal_from else None,
                                                 args.samples)))
        with ThreadPoolExecutor(max_workers=args.jobs) as pool:  # each check is a process of its own
            for (project, name, _), run in zip(jobs, pool.map(lambda job: one_run(job[2]), jobs)):
                entries[(project, name)]["runs"].append(run)
                print(f"{project} {name}: " + (run.get("error") or "done"), file=sys.stderr, flush=True)
        data = {"name": args.name, "set": args.set, "date": datetime.now().isoformat(timespec="seconds"),
                "seconds": round(time.time() - began), "model": model, "runs_per_change": args.runs,
                "samples": args.samples, "projects": {}}
        for (project, name), entry in entries.items():
            data["projects"].setdefault(project, {})[name] = entry
        results.mkdir(exist_ok=True)
        (results / f"{args.name}.json").write_text(json.dumps(data, indent=1), encoding="utf-8")
        shutil.rmtree(work, ignore_errors=True)
    text = table(data)
    (results / f"{args.name}.md").write_text(text, encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
