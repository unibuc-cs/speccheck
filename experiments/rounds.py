"""Apply a set's rule to two rounds: the code before a step, and after it (eval40 to eval42).

    python -m experiments.rounds experiments/results/BEFORE.json experiments/results/AFTER.json

Both rounds are files that experiments/eval35.py wrote on one set. The second is made with
--formal-from the first, so both check the same translations. The set's README says what a run
gains or loses:

- A run of a change with a planted scenario gains if the planted scenario is reported after and
  wasn't before. It loses in the opposite case.
- A run of a change without one gains if it had a finding against the code before and has none
  after. It loses in the opposite case.
- Besides, a run loses if it reports, after and not before, a rule other than its planted scenario
  as against the code. It gains if such a finding goes away. A run without a planted scenario that
  already gained or lost by the second point isn't counted again for the same findings.

The kinds of a set go in groups (GROUPS), one for each fault that a step is meant to fix. A step for
a group stays if its runs' gains beat their losses by at least 3. Over all runs together, the gains
must beat the losses, and at most 2 more runs than before may fail to finish. A group in which fewer
than 3 runs could gain (planted scenarios missed before, other runs with a finding before) doesn't
show its fault. The set's README then says how the step is decided.
"""
import json
import sys
from pathlib import Path

from experiments.eval35 import score

SETS = Path("experiments/sets")
GROUPS = {"eval40": {"A": ("brought", "worded"), "B": ("beside", "raised"), "C": ("asked", "itself")},
          "eval41": {"P": ("over", "beside")}, "eval42": {"P": ("caller",)}}


def one_run(before: dict, after: dict, expected: dict, paths: dict) -> dict:
    """Return what one run gains and loses, and whether it could gain at all."""
    first, second = score(before, expected, paths), score(after, expected, paths)
    planted = {paths[entry["scenario"]] for entry in expected["code"]}
    gain = loss = 0
    if planted:
        could = not first["planted"]
        gain += second["planted"] and not first["planted"]
        loss += first["planted"] and not second["planted"]
    else:
        could = bool(first["code"])
        gain += bool(first["code"]) and not second["code"]
        loss += bool(second["code"]) and not first["code"]
    new = set(second["code"]) - set(first["code"]) - planted
    gone = set(first["code"]) - set(second["code"]) - planted
    if planted or not (gain or loss):
        loss += bool(new)
        gain += bool(gone)
    return {"gain": int(gain), "loss": int(loss), "could": could, "new": sorted(new), "gone": sorted(gone),
            "before": first["code"], "after": second["code"], "planted": sorted(planted),
            "failed": [bool(first.get("error")), bool(second.get("error"))]}


def compare(before: dict, after: dict) -> dict:
    """Return every run of the two rounds, and the counts that the rule needs."""
    runs = []
    for project, changes in before["projects"].items():
        expected = json.loads((SETS / before["set"] / project / "expected.json").read_text(encoding="utf-8"))
        for change, entry in changes.items():
            for number, (first, second) in enumerate(zip(entry["runs"], after["projects"][project][change]["runs"]), 1):
                runs.append({"project": project, "change": change, "kind": expected[change]["kind"], "run": number,
                             **one_run(first, second, expected[change], entry["paths"])})
    groups = {}
    for group, kinds in GROUPS[before["set"]].items():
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
    """Return a table with the runs of each kind that are right before and after: planted reported, or no finding."""
    lines = ["| Kind | Runs | What is counted | Before | After |", "|---|---|---|---|---|"]
    counted: dict[str, list] = {}  # kind -> [what is counted, runs, right before, right after]
    for project, changes in before["projects"].items():
        expected = json.loads((SETS / before["set"] / project / "expected.json").read_text(encoding="utf-8"))
        for change, entry in changes.items():
            planted = bool(expected[change]["code"])
            total = counted.setdefault(expected[change]["kind"], ["planted reported" if planted else "no finding", 0, 0, 0])
            for first, second in zip(entry["runs"], after["projects"][project][change]["runs"]):
                one, two = (score(run, expected[change], entry["paths"]) for run in (first, second))
                right = (one["planted"], two["planted"]) if planted else (not one["code"], not two["code"])
                total[1] += 1
                total[2] += right[0]
                total[3] += right[1]
    order = [kind for kinds in GROUPS[before["set"]].values() for kind in kinds]  # the groups' kinds first
    for kind in sorted(counted, key=lambda kind: order.index(kind) if kind in order else len(order)):
        what, runs, first, second = counted[kind]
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
