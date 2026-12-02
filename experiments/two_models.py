"""two_models.py: the same test set, run with two models, in one table.

    python -m experiments.two_models experiments/results/E44_eval12_qwen.json experiments/results/E44_eval12_next70b.json
    python -m experiments.two_models A.json B.json --runs 3      # only the first 3 runs of each version

Both files are results of evaluate.py on the same set. Nothing is asked of a
model here: the saved formal models are checked again by the solver.

Every planted defect is counted in two ways, because the runs of one version
mostly agree and a count of runs then looks larger than it is:

    by run       "found in 30 of 36 runs"
    by defect    in how many of its runs each planted defect was found:
                 in all of them, in some, in none

Example, three runs of a version with one planted conflict, found in runs 1
and 3: by run that is 2 of 3; by defect it is one conflict found "in some".

A run that did not finish finds nothing: it counts as a run in which every
planted defect of its version was missed. (The tables of evaluate.py leave
such runs out.) Findings marked doubtful are set aside, as in the row
"doubtful conflicts set aside" of those tables.
"""

import argparse
from collections import Counter, defaultdict
from pathlib import Path

from experiments.evaluate import DEFAULT, _change_runs, kind, load, merged_of, reported
from speccheck.checks import find_gaps, settled
from speccheck.logic import Vocabulary

# The tool as it is, with doubtful findings set aside.
CONFIG = {**DEFAULT, "doubtful": False}


def gaps_found(spec: dict, model: dict) -> set:
    """The planted gaps of a plain spec that one formal model shows (as evaluate.gap_scores counts them).

    A planted gap names a requirement by its number. It is found when a gap is
    reported in which an event of that requirement happens.
    """
    vocab = Vocabulary(model["symbols"])
    decided = [settled(rule, CONFIG["settle"], CONFIG["questions"], CONFIG["second"]) for rule in model["rules"]]
    facts = {fact["id"]: vocab.parse(fact["formula"]) for fact in model.get("background", [])
             if fact.get("check", {}).get("verdict") != "rejected"}
    gaps = [gap for gap in find_gaps(vocab, [vocab.rule(rule) for rule in decided if rule.get("status") != "rejected"],
                                     True, doubt=facts)
            if "doubted_by" not in gap]
    return {number for number in spec.get("gaps", [])
            if number <= len(model["rules"])
            and any(gap["when"].get(event) is True for gap in gaps
                    for event in vocab.events_of(model["rules"][number - 1]))}


def score(data: dict, runs: int | None) -> dict:
    """Count what the runs of one result file find.

    runs    use only the first `runs` runs of each version (None: all)

    Returns
        finished   (runs that finished, runs)
        found      {(what, kind of version, version, defect): [found in run 1?, in run 2?, ...]}
                   what is "conflict", "gap" or "unclear rule"
        quiet      [for each run of a version in which nothing was planted as a conflict
                    (a clean spec, a change that should give nothing): does it report a conflict?]
        other      conflicts that nobody planted, in all runs
        statuses   how the rules of the finished runs were translated: accepted, ambiguous, rejected
        cost       the mean of what a finished run asked of the model
    """
    seen, kept = Counter(), []
    for run in data["runs"]:
        seen[run["spec"]] += 1
        if runs is None or seen[run["spec"]] <= runs:
            kept.append(run)
    ok_runs = [run for run in kept if "models" in run]
    # A set may hold plain specs and changes side by side (specs/ does).
    with_change = [run for run in ok_runs if "change" in data["specs"][run["spec"]]]
    scored = _change_runs(data, with_change, [("", CONFIG)]) if with_change else {}
    place = {id(run): position for position, run in enumerate(with_change)}
    found, quiet, other, statuses = defaultdict(list), [], 0, Counter()

    def quiet_version(name: str) -> bool:
        return data["specs"][name].get("nothing", kind(name) == "clean")

    # A run that did not finish: every planted defect of its version is missed.
    for run in kept:
        if "models" in run:
            continue
        spec = data["specs"][run["spec"]]
        for what, key in (("conflict", "conflicts"), ("gap", "gaps"), ("unclear rule", "ambiguous")):
            for index in range(len(spec.get(key, []))):
                found[what, kind(run["spec"]), run["spec"], index].append(False)

    for run in ok_runs:
        name, spec = run["spec"], data["specs"][run["spec"]]
        statuses.update(rule.get("status", "accepted") for rule in run["models"][0]["rules"])
        if "change" in spec:
            result = scored["", place[id(run)]]
            merged = merged_of(spec)
            label = {f"{s['capability']}/{s['requirement']}/{s['scenario']}": rule
                     for rule, s in merged.scenarios.items() if s["status"] not in ("removed", "replaced")}
            hits = {"conflicts": [frozenset(label[n] for n in group) in result["conflicts"]
                                  for group in spec.get("conflicts", [])],
                    "gaps": [label[n] in result["gap_found"] for n in spec.get("gaps", [])],
                    "ambiguous": [label[n] in result["flags"] for n in spec.get("ambiguous", [])]}
            extra = result["conflicts"] - result["expected"] - result["allowed"]
        else:
            conflicts, ambiguous = reported(run, CONFIG)
            expected = [tuple(sorted(group)) for group in spec.get("conflicts", [])]
            allowed = {tuple(sorted(group)) for group in spec.get("allowed", [])}
            shown = gaps_found(spec, run["models"][0])
            hits = {"conflicts": [group in conflicts for group in expected],
                    "gaps": [number in shown for number in spec.get("gaps", [])],
                    "ambiguous": [number in ambiguous for number in spec.get("ambiguous", [])]}
            extra = conflicts - set(expected) - allowed
        for what, key in (("conflict", "conflicts"), ("gap", "gaps"), ("unclear rule", "ambiguous")):
            for index, hit in enumerate(hits[key]):
                found[what, kind(name), name, index].append(hit)
        other += len(extra)
        if quiet_version(name):
            quiet.append(bool(extra))

    # A version that should give nothing, and whose run did not finish, reports nothing.
    quiet += [False for run in kept if "models" not in run and quiet_version(run["spec"])]
    costs = [run["cost"] for run in ok_runs if run.get("cost")]
    return {
        "model": data.get("model", "?"),
        "finished": (len(ok_runs), len(kept)),
        "found": dict(found),
        "quiet": quiet,
        "other": other,
        "statuses": statuses,
        "cost": {key: sum(cost[key] for cost in costs) / len(costs) for key in ("requests", "completion_tokens")}
                if costs else None,
    }


def by_run(hits: list[list[bool]]) -> str:
    return f"{sum(map(sum, hits))} of {sum(map(len, hits))}"


def by_defect(hits: list[list[bool]]) -> str:
    """In all runs / in some / in none."""
    every = sum(all(runs) for runs in hits)
    none = sum(not any(runs) for runs in hits)
    return f"{every} / {len(hits) - every - none} / {none}"


def table(first: dict, second: dict) -> str:
    """The Markdown table of two scored files, and the planted defects on which the two differ."""
    lines = [f"| | {first['model']} | {second['model']} |", "|---|---|---|"]

    def row(label: str, cell) -> None:
        lines.append(f"| {label} | {cell(first)} | {cell(second)} |")

    row("runs that finish", lambda s: f"{s['finished'][0]} of {s['finished'][1]}")
    keys = sorted(set(first["found"]) | set(second["found"]))
    for what in ("conflict", "gap", "unclear rule"):
        mine = [key for key in keys if key[0] == what]
        if not mine:
            continue
        plural = {"conflict": "conflicts", "gap": "gaps", "unclear rule": "unclear rules"}[what]

        def cells(only: list, count) -> callable:
            return lambda s: count([s["found"][key] for key in only if key in s["found"]])

        row(f"planted {plural} found, by run", cells(mine, by_run))
        row(f"planted {plural}: in all runs / in some / in none", cells(mine, by_defect))
        kinds = sorted({key[1] for key in mine})
        if what == "conflict" and len(kinds) > 1:
            for one in kinds:
                row(f"- of kind `{one}`, by run", cells([key for key in mine if key[1] == one], by_run))
    row("runs of a version without a planted conflict, with a conflict",
        lambda s: f"{sum(s['quiet'])} of {len(s['quiet'])}" if s["quiet"] else "none in this set")
    row("conflicts that nobody planted, in all runs", lambda s: str(s["other"]))

    def shares(s: dict) -> str:
        total = sum(s["statuses"].values()) or 1
        return ", ".join(f"{name} {100 * s['statuses'][name] / total:.0f}%"
                         for name in ("accepted", "ambiguous", "rejected"))

    row("the rules, as translated", shares)
    row("a run asks of the model",
        lambda s: (f"{s['cost']['requests']:.0f} requests, {s['cost']['completion_tokens']:,.0f} tokens written"
                   if s["cost"] else "not recorded"))

    differ = [f"- {key[0]} {key[3] + 1} of `{key[2]}`: "
              f"{sum(first['found'].get(key, []))} of {len(first['found'].get(key, []))} runs, "
              f"and {sum(second['found'].get(key, []))} of {len(second['found'].get(key, []))}"
              for key in keys
              if sum(first["found"].get(key, [])) * len(second["found"].get(key, [1]))
              != sum(second["found"].get(key, [])) * len(first["found"].get(key, [1]))]
    return "\n".join(lines + ["", f"Planted defects on which the two differ ({len(differ)} of {len(keys)}), "
                                  f"first model and second:", "", *(differ or ["- none"])]) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("first", type=Path, help="a result file of evaluate.py")
    parser.add_argument("second", type=Path, help="the result file of the same set with the other model")
    parser.add_argument("--runs", type=int, help="use only the first N runs of each version")
    args = parser.parse_args()
    print(table(score(load(args.first), args.runs), score(load(args.second), args.runs)))


if __name__ == "__main__":
    main()
