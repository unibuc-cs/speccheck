"""eval39.py: does a second draw of translations bring back the rules that a split left out?

    python -m experiments.eval35 --set eval39 --base-url URL --contentops OPENSPEC --name eval39 --keep DIR
    python -m experiments.eval39 --keep DIR --contentops OPENSPEC --name eval39

The first command checks every change of experiments/sets/eval39 five times with the code of the
draw, on the specs alone (the set has no catalog), and keeps the formal model of every run under DIR.
The draw (step 72) missed the rule of the set and was taken out of speccheck/formalize.py (E53); its
code is in commit 6aed073, and the first command needs that commit. This script takes each kept model
as it is, after the draw, and as it was before it (undo_second_draw below: the same translations,
without what the draw took and added). It checks both again without the LLM (the tool's own command,
with --formal and no --base-url) and counts, by the rule of the set's README:

    left out  the rules of all documents that are rejected because their translations split
    gains     runs in which the planted pair is found after the draw and not before
    losses    runs in which the planted pair is found before the draw and not after; and every
              contradiction that is not doubtful, found after the draw and not before in a run,
              other than the planted pair

It writes what it counted for every run to experiments/results/<name>_draw.json, and the tables to
<name>_draw.md.
"""

import argparse
import copy
import json
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from experiments.eval35 import EXAMPLES, SETS, labels
from speccheck.checks import is_doubtful

SET = SETS / "eval39"


def undo_second_draw(formal: dict) -> dict:
    """A kept formal model as it was before the second draw, as a new dict.

    The draw wrote into the model which rules took a new translation, as they were ("taken"), and of
    the rest of the model what it was before ("before"): the length of every list, the old value of
    every other entry that changed, and the old check of every fact that it asked about again.
    """
    record = formal.get("second_draw", {})
    model = copy.deepcopy({key: value for key, value in formal.items() if key != "second_draw"})
    if not record.get("taken"):
        return model
    before = record["before"]
    for key in [key for key, value in model.items() if isinstance(value, list)]:
        if key in before["lengths"]:
            model[key] = model[key][:before["lengths"][key]]
        else:
            del model[key]
    for key, value in before["values"].items():
        if value is None:
            model.pop(key, None)
        else:
            model[key] = value
    model["rules"] = [copy.deepcopy(record["taken"].get(rule["id"], rule)) for rule in model["rules"]]
    for fact in model["background"]:
        if fact["id"] in before["checks"]:
            if before["checks"][fact["id"]] is None:
                fact.pop("check", None)
            else:
                fact["check"] = before["checks"][fact["id"]]
    return model


def left_out(model: dict) -> list[str]:
    """The rules of a model that are rejected because their translations split."""
    return [rule["id"] for rule in model["rules"]
            if rule["status"] == "rejected" and not rule.get("empty") and len(rule.get("clusters", [])) > 1]


def findings(change: Path, project: str, against: str | None, files: list[Path], out: Path) -> list[dict]:
    """What the tool's own command reports from saved formal models, without the LLM."""
    command = [sys.executable, "-m", "speccheck", "--change", str(change), "--formal", *map(str, files),
               "--whole-run", "--examples", EXAMPLES[project], "--out", str(out)]
    if against:
        command += ["--against", against]
    done = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if done.returncode != 0:
        raise RuntimeError(done.stderr.strip()[-400:])
    return json.loads((out / "findings.json").read_text(encoding="utf-8"))


def contradictions(found: list[dict]) -> set[frozenset]:
    return {frozenset(finding["rules"]) for finding in found
            if finding["type"] == "conflict" and not is_doubtful(finding)}


def one_run(job: tuple) -> dict:
    """Both models of one kept run: what is left out, and what is found."""
    project, change, against, run, pair, work = job
    counted = {"run": run.name}
    models = {}
    for which in ("after", "before"):
        folder = work / which
        folder.mkdir(parents=True)
        for file in sorted(run.glob("formal*.json")):
            model = json.loads(file.read_text(encoding="utf-8"))
            if which == "after":
                record = model.get("second_draw", {})
                counted.setdefault("asked", []).extend(record.get("asked", []))
                counted.setdefault("taken", []).extend(record.get("taken", {}))
                counted["seconds"] = counted.get("seconds", 0) + record.get("seconds", 0)
            else:
                model = undo_second_draw(model)
            (folder / file.name).write_text(json.dumps(model), encoding="utf-8")
            counted.setdefault("left_out", {}).setdefault(which, []).extend(left_out(model))
        models[which] = contradictions(findings(change, project, against, sorted(folder.glob("formal*.json")),
                                                folder / "out"))
    counted["pair"] = {which: any(pair <= found for found in models[which]) for which in models}
    counted["new"] = sorted(sorted(found) for found in models["after"] - models["before"] if not pair <= found)
    counted["gone"] = sorted(sorted(found) for found in models["before"] - models["after"] if not pair <= found)
    return counted


def table(data: dict) -> str:
    runs = [(project, name, entry["kind"], run) for project, changes in data["projects"].items()
            for name, entry in changes.items() for run in entry["runs"]]
    done = [one for one in runs if "error" not in one[3]]
    before = sum(len(run["left_out"]["before"]) for *_, run in done)
    after = sum(len(run["left_out"]["after"]) for *_, run in done)
    pairs = [run for _, _, kind, run in done if kind == "pair"]
    gains = sum(run["pair"]["after"] and not run["pair"]["before"] for run in pairs)
    lost = sum(run["pair"]["before"] and not run["pair"]["after"] for run in pairs)
    new = sum(len(run["new"]) for *_, run in done)
    lines = [f"# {data['name']}: the second draw on eval39, {len(done)} runs of {len(runs)}", "",
             "| What is counted | Before the draw | After |", "|---|---|---|",
             f"| Rules left out because their translations split (all documents) | {before} | {after} |",
             f"| Runs of a `pair` change in which the planted pair is found | "
             f"{sum(run['pair']['before'] for run in pairs)} of {len(pairs)} | "
             f"{sum(run['pair']['after'] for run in pairs)} of {len(pairs)} |", "",
             f"The draw was asked about {sum(len(run['asked']) for *_, run in done)} rules in "
             f"{sum(bool(run['asked']) for *_, run in done)} runs, took {sum(len(run['taken']) for *_, run in done)}, "
             f"and took {sum(run['seconds'] for *_, run in done)} seconds in all.", "",
             f"Gains (runs that find the planted pair only after the draw): {gains}. Losses: {lost} runs that "
             f"find it only before, and {new} contradictions that are new after the draw and not the planted "
             f"pair.", "",
             "| Project | Change | Kind | Left out before, after | Planted pair before, after | New contradictions |",
             "|---|---|---|---|---|---|"]
    for project, name, kind, run in runs:
        if "error" in run:
            lines.append(f"| {project} | `{name}` {run['run']} | {kind} | did not finish: {run['error'][:80]} | | |")
            continue
        planted = f"{int(run['pair']['before'])}, {int(run['pair']['after'])}" if kind == "pair" else ""
        lines.append(f"| {project} | `{name}` {run['run']} | {kind} | {len(run['left_out']['before'])}, "
                     f"{len(run['left_out']['after'])} | {planted} | "
                     f"{'; '.join('-'.join(found) for found in run['new'])} |")
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--keep", type=Path, required=True, help="where the round of eval35.py kept the formal models")
    parser.add_argument("--contentops", type=Path, required=True, help="the openspec folder of the fetched TestingTheAgents")
    parser.add_argument("--name", default="eval39", help="output name: experiments/results/<name>_draw.json and .md")
    parser.add_argument("--jobs", type=int, default=8, help="checks at once")
    args = parser.parse_args()
    work = Path(tempfile.mkdtemp(prefix="eval39_"))
    jobs, data = [], {"name": args.name, "projects": {}}
    for project in sorted(folder.name for folder in SET.iterdir() if (folder / "expected.json").exists()):
        expected = json.loads((SET / project / "expected.json").read_text(encoding="utf-8"))
        openspec = work / project / "openspec"
        shutil.copytree(args.contentops / "specs" if project == "contentops" else SET / project / "openspec" / "specs",
                        openspec / "specs")
        shutil.copytree(SET / project / "openspec" / "changes", openspec / "changes")
        for name, answer in expected.items():
            change = openspec / "changes" / name
            paths = labels(change, answer.get("against"))
            pair = frozenset(paths[path] for path in answer["conflicts"][0]) if answer["conflicts"] else frozenset({None})
            entry = data["projects"].setdefault(project, {})[name] = {"kind": answer["kind"], "runs": []}
            for run in sorted((args.keep / project / name).glob("run*"), key=lambda folder: int(folder.name[3:])):
                jobs.append((entry, (project, change, answer.get("against"), run, pair,
                                     work / "runs" / project / name / run.name)))

    def safely(job: tuple) -> dict:
        try:
            return one_run(job)
        except Exception as error:  # a run that cannot be checked again is counted as not finished
            return {"run": job[3].name, "error": str(error)}

    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        for (entry, _), counted in zip(jobs, pool.map(lambda job: safely(job[1]), jobs)):
            entry["runs"].append(counted)
    shutil.rmtree(work, ignore_errors=True)
    results = Path("experiments/results")
    results.mkdir(exist_ok=True)
    (results / f"{args.name}_draw.json").write_text(json.dumps(data, indent=1), encoding="utf-8")
    text = table(data)
    (results / f"{args.name}_draw.md").write_text(text, encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
