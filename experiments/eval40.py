"""eval40.py: the rule of experiments/sets/eval40 on two rounds, the code before and after the repairs.

    python -m experiments.eval40 experiments/results/BEFORE.json experiments/results/AFTER.json

Both rounds are files of experiments/eval35.py on eval40, the second made with --formal-from the first, so
that they check the same translations. What a run gains or loses (the set's README):

- a run of a kind with a planted scenario (brought, worded, beside, itself) gains if the planted
  scenario is reported after and was not before, and loses in the opposite case;
- a run of raised or asked gains if it had a finding against the code before and has none after,
  and loses in the opposite case;
- besides, a run loses if it reports, after and not before, a rule as against the code that is not its
  planted scenario, and gains if such a finding is gone. A run of raised or asked that already gained
  or lost by the first question is not counted again for the same findings.

The kinds go in three groups: A = brought and worded, B = beside and raised, C = asked and itself. A
repair for a group stays if the gains of its runs are more than the losses by at least 3; for all of them
together the gains over all runs are more than the losses, and at most 2 runs more than before do not
finish. A group in which fewer than 3 runs could gain (planted scenarios missed before, raised or asked
runs with a finding before) does not show its fault: then the set's README says how the repair is decided.
"""
import json
import sys
from pathlib import Path

from experiments.eval35 import score

SETS = Path("experiments/sets/eval40")
GROUPS = {"A": ("brought", "worded"), "B": ("beside", "raised"), "C": ("asked", "itself")}
PLANTED = ("brought", "worded", "beside", "itself")


def one_run(kind: str, before: dict, after: dict, expected: dict, paths: dict) -> dict:
    """What one run gains and loses, and whether it could gain at all."""
    first, second = score(before, expected, paths), score(after, expected, paths)
    planted = {paths[entry["scenario"]] for entry in expected["code"]}
    gain = loss = 0
    if kind in PLANTED:
        could = not first["planted"]
        gain += second["planted"] and not first["planted"]
        loss += first["planted"] and not second["planted"]
    else:
        could = bool(first["code"])
        gain += bool(first["code"]) and not second["code"]
        loss += bool(second["code"]) and not first["code"]
    new = set(second["code"]) - set(first["code"]) - planted
    gone = set(first["code"]) - set(second["code"]) - planted
    if kind in PLANTED or not (gain or loss):
        loss += bool(new)
        gain += bool(gone)
    return {"gain": int(gain), "loss": int(loss), "could": could, "new": sorted(new), "gone": sorted(gone),
            "before": first["code"], "after": second["code"], "planted": sorted(planted),
            "failed": [bool(first.get("error")), bool(second.get("error"))]}


def compare(before: dict, after: dict) -> dict:
    """Every run of the two rounds, and the counts of the rule."""
    runs = []
    for project, changes in before["projects"].items():
        expected = json.loads((SETS / project / "expected.json").read_text(encoding="utf-8"))
        for change, entry in changes.items():
            kind = expected[change]["kind"]
            for number, (first, second) in enumerate(zip(entry["runs"], after["projects"][project][change]["runs"]), 1):
                runs.append({"project": project, "change": change, "kind": kind, "run": number,
                             **one_run(kind, first, second, expected[change], entry["paths"])})
    groups = {}
    for group, kinds in GROUPS.items():
        mine = [run for run in runs if run["kind"] in kinds]
        gains, losses = sum(run["gain"] for run in mine), sum(run["loss"] for run in mine)
        could = sum(run["could"] for run in mine)
        groups[group] = {"kinds": kinds, "runs": len(mine), "gains": gains, "losses": losses, "could": could,
                         "shows": could >= 3, "met": gains - losses >= 3}
    failed = [sum(run["failed"][index] for run in runs) for index in (0, 1)]
    together = {"gains": sum(run["gain"] for run in runs), "losses": sum(run["loss"] for run in runs),
                "failed_before": failed[0], "failed_after": failed[1]}
    together["met"] = together["gains"] > together["losses"] and failed[1] - failed[0] <= 2
    return {"runs": runs, "groups": groups, "together": together}


def kinds_table(before: dict, after: dict) -> list[str]:
    """For each kind, the runs right before and after: planted reported, or no finding."""
    lines = ["| Kind | Runs | What is counted | Before | After |", "|---|---|---|---|---|"]
    counted: dict[str, list[int]] = {}
    for project, changes in before["projects"].items():
        expected = json.loads((SETS / project / "expected.json").read_text(encoding="utf-8"))
        for change, entry in changes.items():
            kind = expected[change]["kind"]
            for first, second in zip(entry["runs"], after["projects"][project][change]["runs"]):
                one, two = (score(run, expected[change], entry["paths"]) for run in (first, second))
                right = (one["planted"], two["planted"]) if kind in PLANTED else (not one["code"], not two["code"])
                total = counted.setdefault(kind, [0, 0, 0])
                total[0] += 1
                total[1] += right[0]
                total[2] += right[1]
    for kind in ("brought", "worded", "beside", "raised", "asked", "itself"):
        runs, first, second = counted.get(kind, [0, 0, 0])
        what = "planted reported" if kind in PLANTED else "no finding"
        lines.append(f"| `{kind}` | {runs} | {what} | {first} | {second} |")
    return lines


def main() -> None:
    before, after = (json.loads(Path(path).read_text(encoding="utf-8")) for path in sys.argv[1:3])
    result = compare(before, after)
    lines = kinds_table(before, after) + ["", "| Group | Kinds | Runs | Could gain | Gains | Losses | Rule met |",
                                          "|---|---|---|---|---|---|---|"]
    for group, counts in result["groups"].items():
        met = ("yes" if counts["met"] else "no") if counts["shows"] else "the set does not show the fault"
        lines.append(f"| {group} | {', '.join(counts['kinds'])} | {counts['runs']} | {counts['could']} | "
                     f"{counts['gains']} | {counts['losses']} | {met} |")
    together = result["together"]
    lines += ["", f"All together: {together['gains']} gains, {together['losses']} losses; runs that did not finish "
                  f"{together['failed_before']} before, {together['failed_after']} after; met: "
                  f"{'yes' if together['met'] else 'no'}", "", "Runs that gained or lost:", ""]
    for run in result["runs"]:
        if run["gain"] or run["loss"]:
            lines.append(f"- {run['project']} `{run['change']}` ({run['kind']}) run {run['run']}: "
                         f"gain {run['gain']}, loss {run['loss']}; before {run['before']}, after {run['after']}"
                         + (f"; new {run['new']}" if run["new"] else "") + (f"; gone {run['gone']}" if run["gone"] else ""))
    print("\n".join(lines))


if __name__ == "__main__":
    main()
