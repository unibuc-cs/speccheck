"""Compare every set checked with 8 answers to every question and with 4, side by side (E57). No LLM.

    python -m experiments.compare_samples --sets out/e57             # the folders that the rounds of evaluate.py read
    python -m experiments.compare_samples --agents 4 out/agents_4    # the four checks of TestingTheAgents, as one round
    python -m experiments.compare_samples                            # the table, from the saved rounds

Everything that speccheck counts is asked `--samples` times (8 by default). E57 ran every set once with 8
answers and once with 4, on the same code and the same server. Each round is saved under
experiments/results as E57_<group>_<8 or 4>.json:

    kiro, single, changes, wholerun, real
                the rounds of evaluate.py. Each holds several sets in one folder, with every spec named after
                its set ("eval20__parcels_cross"), so one round runs them all at once. --sets writes these
                folders from experiments/sets and specs/
    eval35 to eval42
                the rounds of eval35.py, one set each
    agents      the four changes of TestingTheAgents, checked at once with the command in commands.md,
                section 9, each into DIR/<name of the change>. --agents N DIR saves what they wrote
                (findings.json, code_rules.json, usage.json) as the round with N answers

The table (experiments/results/E57.md) has one row for each set and number of answers. It shows what the
model was asked on average per run (LLM.usage: requests, prompt tokens and answer tokens) and what the run
found, scored the way evaluate.py and eval35.py score it. evaluate.py's scores come in two configurations:
the default one, and the same with the doubtful conflicts set aside (the number in brackets).
"""

import argparse
import json
import shutil
import sys
from collections import Counter
from pathlib import Path

from experiments import eval35
from experiments import evaluate
from speccheck.checks import find_gaps, is_doubtful, settled
from speccheck.logic import Vocabulary

RESULTS = Path("experiments/results")
SETS = Path("experiments/sets")
# The groups of evaluate.py's rounds: the sets in each, and the group's heading in the table.
GROUPS = {
    "kiro": ([], "The four examples of specs/ (three runs each)"),
    "single": (["eval", "eval2", "eval3", "eval4", "eval5", "eval6", "eval7", "eval8", "eval9", "eval10",
                "eval12", "eval16", "eval17", "eval18", "eval19", "size", "size2"], "Single documents"),
    "changes": (["change_dev", "eval11", "eval13", "eval14", "mixed"], "OpenSpec changes that we wrote"),
    "wholerun": ([f"eval{number}" for number in range(20, 34)],
                 "Changes to projects about an assistant that calls tools (--whole-run)"),
    "real": (["real1", "real2", "real3", "real4", "real5"], "Changes of the OpenSpec tool's own repository"),
}
CATALOG = ("eval37", "eval38", "eval40", "eval41", "eval42", "eval35", "eval36")
CONFIGS = [("default", dict(evaluate.DEFAULT)), ("aside", {**evaluate.DEFAULT, "doubtful": False})]
# The authors' four reasons why one change of TestingTheAgents can't be built, each found by the rules that
# experiments/TestingAgents/README.md names for it (labels as of the project's commit 0bd90fc).
TAKEDOWN = "add-instant-bulk-takedown-workflow"
REASONS = {
    "two contracts on one function": lambda f: f["type"] == "conflict" and {"R484", "R486"} <= set(f["rules"]),
    "a takedown without an approval": lambda f: f["type"] == "conflict" and {"R57", "R478"} <= set(f["rules"]),
    "the batch against the budget": lambda f: bool(
        (f["type"] == "conflict" and len(set(f["rules"]) & {"R474", "R475", "R477"}) >= 2)
        or (f["type"] == "code" and set(f["rules"]) & {"R474", "R475", "R477"})),
    "the hand-over, against the code": lambda f: bool(f["type"] == "code" and set(f["rules"]) & {"R482", "R483"}),
}


def write_sets(out: Path) -> None:
    """Write the folders of the groups, out/<group>/<set>__<spec>: copies of the specs that have an expected.json."""
    for group, (sets, _) in GROUPS.items():
        if group == "kiro":  # the examples of specs/: the spec and its expected findings, nothing that a run wrote
            for folder in sorted(Path("specs").glob("*/expected.json")):
                target = out / group / f"specs__{folder.parent.name}"
                target.mkdir(parents=True)
                for item in folder.parent.iterdir():
                    if item.name in ("expected.json", "requirements.md", "spec.md"):
                        shutil.copy(item, target / item.name)
                    elif item.name == "openspec":
                        shutil.copytree(item, target / "openspec")
            continue
        for name in sets:
            for folder in sorted((SETS / name).glob("*/expected.json")):
                shutil.copytree(folder.parent, out / group / f"{name}__{folder.parent.name}")


def save_agents(answers: int, folder: Path) -> None:
    """Save what the four checks of TestingTheAgents wrote in DIR/<change>/ as one round, E57_agents_<answers>.json."""
    changes = {out.name: {name: json.loads((out / f"{name}.json").read_text(encoding="utf-8"))
                          for name in ("findings", "code_rules", "usage")}
               for out in sorted(folder.iterdir()) if (out / "usage.json").exists()}
    # The four ran at once on one server: the round took as long as the slowest of them.
    data = {"name": f"E57_agents_{answers}", "samples": answers,
            "seconds": max(entry["usage"]["seconds"] for entry in changes.values()), "changes": changes}
    (RESULTS / f"E57_agents_{answers}.json").write_text(json.dumps(data, indent=1), encoding="utf-8")


def mean_cost(costs: list[dict]) -> dict:
    """Return what the model was asked on average per run."""
    costs = [cost for cost in costs if cost]
    keys = ("requests", "prompt_tokens", "completion_tokens", "seconds")
    return {key: sum(cost[key] for cost in costs) / len(costs) for key in keys if costs and key in costs[0]}


def spec_scores(data: dict, runs: list[dict], found: set) -> Counter:
    """Score plain specs as evaluate.spec_tables does, and their gaps as evaluate.gap_scores does (once for each event).

    found  collects what was planted and found, each as (spec, the planted thing), to see which are found
           with one number of answers and not with the other
    """
    out = Counter()
    for label, config in CONFIGS:
        for run in runs:
            spec = data["specs"][run["spec"]]
            expected = {tuple(sorted(group)) for group in spec.get("conflicts", [])}
            allowed = {tuple(sorted(group)) for group in spec.get("allowed", [])}
            conflicts, ambiguous = evaluate.reported(run, config)
            out[f"{label} found"] += len(expected & conflicts)
            out[f"{label} planted"] += len(expected)
            out[f"{label} other"] += len(conflicts - expected - allowed)
            if evaluate.kind(run["spec"]) == "clean":
                out[f"{label} quiet runs"] += 1
                out[f"{label} quiet runs with a conflict"] += bool(conflicts - expected - allowed)
            if label == "aside":
                found.update((run["spec"], group) for group in expected & conflicts)
            if label == "default":
                wanted = set(spec.get("ambiguous", []))
                out["ambiguities found"] += len(ambiguous & wanted)
                out["ambiguities planted"] += len(wanted)
                out["ambiguity flags"] += len(ambiguous - wanted)
    for run in runs:
        spec, model = data["specs"][run["spec"]], run["models"][0]
        vocab = Vocabulary(model["symbols"])
        decided = [settled(rule, True) for rule in model["rules"]]
        facts = {fact["id"]: vocab.parse(fact["formula"]) for fact in model.get("background", [])
                 if fact.get("check", {}).get("verdict") != "rejected"}
        gaps = find_gaps(vocab, [vocab.rule(rule) for rule in decided if rule.get("status") != "rejected"],
                         True, doubt=facts)
        for number in spec.get("gaps", []):
            events = vocab.events_of(model["rules"][number - 1]) if number <= len(model["rules"]) else set()
            out["gaps planted"] += 1
            if any(gap["when"].get(event) is True for gap in gaps for event in events):
                out["gaps found"] += 1
                found.add((run["spec"], "gap", number))
    return out


def change_scores(data: dict, runs: list[dict], found: set) -> Counter:
    """Score OpenSpec changes as evaluate.change_tables does (evaluate.change_run). `found` is as in spec_scores."""
    scored = evaluate._change_runs(data, runs, CONFIGS)
    out = Counter()
    for label, _ in CONFIGS:
        for index, run in enumerate(runs):
            result, spec = scored[label, index], data["specs"][run["spec"]]
            other = result["conflicts"] - result["expected"] - result["allowed"]
            out[f"{label} found"] += len(result["expected"] & result["conflicts"])
            out[f"{label} planted"] += len(result["expected"])
            out[f"{label} other"] += len(other)
            if spec.get("nothing", evaluate.kind(run["spec"]) == "clean"):
                out[f"{label} quiet runs"] += 1
                out[f"{label} quiet runs with a conflict"] += bool(other)
            if label == "aside":
                found.update((run["spec"], group) for group in result["expected"] & result["conflicts"])
            if label == "default":
                found.update((run["spec"], "gap", rule) for rule in result["gap_found"])
                out["gaps found"] += len(result["gap_found"])
                out["gaps planted"] += len(result["gap_planted"])
                out["ambiguities found"] += len(result["flags"] & result["ambiguous"])
                out["ambiguities planted"] += len(result["ambiguous"])
                out["ambiguity flags"] += len(result["flags"] - result["ambiguous"])
    return out


def evaluate_rows(group: str) -> list[tuple]:
    """Return one row for each set of the group and number of answers, and one for the whole group.

    A row is (set, answers, runs, cost, scores, found): cost is what the model was asked on average per
    run, scores holds the counts, and found the planted things that were found.
    """
    rows = []
    for answers in (8, 4):
        source = RESULTS / f"E57_{group}_{answers}.json"
        if not source.exists():
            continue
        data = evaluate.load(source)
        sets = sorted({name.split("__")[0] for name in data["specs"]}, key=lambda name: (len(name), name))
        for name in sets + (["all"] if len(sets) > 1 else []):
            runs = [run for run in data["runs"] if name == "all" or run["spec"].startswith(name + "__")]
            ok = [run for run in runs if "models" in run]
            scores, found = Counter(failed=len(runs) - len(ok)), set()
            for run in ok:  # how the translations of each rule came out (formalize._judge)
                scores.update("rules " + rule.get("status", "accepted") for rule in run["models"][0]["rules"])
            plain = [run for run in ok if "change" not in data["specs"][run["spec"]]]
            changes = [run for run in ok if "change" in data["specs"][run["spec"]]]
            if plain:
                scores.update(spec_scores(data, plain, found))
            if changes:
                scores.update(change_scores(data, changes, found))
            last = name == (["all"] if len(sets) > 1 else sets)[-1]  # the round's time goes in its last row only
            rows.append((name, answers, len(runs), {**mean_cost([run.get("cost") for run in runs]),
                                                    "round": data.get("seconds") if last else None}, scores, found))
    return rows


def catalog_rows() -> list[tuple]:
    """Return one row for each set of the check against the code and number of answers, counted as eval35.table does."""
    rows = []
    for name in CATALOG:
        for answers in (8, 4):
            source = RESULTS / f"E57_{name}_{answers}.json"
            if not source.exists():
                continue
            data = json.loads(source.read_text(encoding="utf-8"))
            scores, costs, found = Counter(), [], set()
            for project, changes in data["projects"].items():
                expected = json.loads((SETS / data["set"] / project / "expected.json").read_text(encoding="utf-8"))
                for change, entry in changes.items():
                    answer, planted = expected[change], {entry["paths"][p["scenario"]] for p in expected[change]["code"]}
                    for run in entry["runs"]:
                        costs.append(run.get("cost"))
                        score = eval35.score(run, answer, entry["paths"])
                        scores["failed"] += score.get("error", False)
                        scores.update("about the change: " + finding["type"] for finding in run.get("findings", [])
                                      if finding.get("about_change") and not is_doubtful(finding))
                        if score["planted"] or (score["pair"] and not answer["code"]):
                            found.add((name, project, change))
                        if answer["code"]:  # a demand that the code does not allow is planted
                            scores["demands planted"] += 1
                            scores["demands reported"] += score["planted"]
                            scores["another rule against the code"] += bool(set(score["code"]) - planted)
                        elif answer["conflicts"]:  # a contradiction is planted
                            scores["pairs planted"] += 1
                            scores["pairs found"] += score["pair"]
                        else:  # the code allows the change: no finding against the code is right
                            scores["quiet runs"] += 1
                            scores["quiet runs with a finding"] += bool(score["code"])
            rows.append((name, answers, len(costs), {**mean_cost(costs), "round": data.get("seconds")}, scores,
                         found))
    return rows


def agents_rows() -> list[tuple]:
    """Return rows for the four changes of TestingTheAgents: the authors' reasons found, and findings where none should be."""
    rows = []
    for answers in (8, 4):
        source = RESULTS / f"E57_agents_{answers}.json"
        if not source.exists():
            continue
        data = json.loads(source.read_text(encoding="utf-8"))
        scores, found = Counter(), set()
        for change, entry in data["changes"].items():
            mine = reported(entry["findings"])
            if change == TAKEDOWN:
                for reason, test in REASONS.items():
                    parts = [f.get("parts", "one document") for f in mine if test(f)]
                    scores["reasons"] += 1
                    scores["reasons found"] += bool(parts)
                    scores[reason] = ", ".join(parts) or "no"
                    if parts:
                        found.add(reason)
                scores["findings on the takedown"] = len(mine)
            else:
                scores["findings on the three others"] += len(mine)
        costs = [entry["usage"] for entry in data["changes"].values()]
        rows.append(("TestingTheAgents", answers, len(costs), {**mean_cost(costs), "round": data.get("seconds")},
                     scores, found))
    return rows


def reported(findings: list[dict]) -> list[dict]:
    """Return the findings a change's report shows as its own: contradictions that aren't doubtful, and those against the code."""
    return [finding for finding in findings if finding.get("about_change")
            and finding["type"] in ("conflict", "code") and not is_doubtful(finding)]


def ratio(scores: Counter, found: str, total: str) -> str:
    return f"{scores[found]}/{scores[total]}" if scores[total] else "-"


def cost_cells(runs: int, cost: dict, failed: int) -> list[str]:
    return [f"{runs}" + (f" ({failed} failed)" if failed else ""), f"{cost.get('requests', 0):,.0f}",
            f"{cost.get('prompt_tokens', 0) / 1000:,.1f}k", f"{cost.get('completion_tokens', 0) / 1000:,.1f}k"]


HEAD = "| Set | Answers | Runs | Requests per run | Prompt tokens per run | Answer tokens per run | "


def render_evaluate(rows: list[tuple]) -> list[str]:
    lines = [HEAD + "Planted conflicts found (doubtful set aside) | Runs where nothing may be found, with a conflict "
                    "(aside) | Other conflicts (aside) | Planted gaps found | Planted ambiguities found | Other "
                    "ambiguity flags | Rules: one meaning, two readings, rejected |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for name, answers, runs, cost, s, _ in rows:
        lines.append("| " + " | ".join([name, str(answers), *cost_cells(runs, cost, s["failed"]),
                                         f"{ratio(s, 'default found', 'default planted')} "
                                         f"({ratio(s, 'aside found', 'aside planted')})",
                                         ratio(s, "aside quiet runs with a conflict", "aside quiet runs"),
                                         str(s["aside other"]), ratio(s, "gaps found", "gaps planted"),
                                         ratio(s, "ambiguities found", "ambiguities planted"), str(s["ambiguity flags"]),
                                         f"{s['rules accepted']}, {s['rules ambiguous']}, {s['rules rejected']}"])
                     + " |")
    return lines


def render_catalog(rows: list[tuple]) -> list[str]:
    lines = [HEAD + "Seconds per run | Planted demands reported | Changes that the code allows, with a finding against "
                    "the code | Runs with another rule reported against the code | Planted contradictions found "
                    "| Findings about the change, not doubtful: contradictions, gaps, ambiguities |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for name, answers, runs, cost, s, _ in rows:
        lines.append("| " + " | ".join([name, str(answers), *cost_cells(runs, cost, s["failed"]),
                                         f"{cost.get('seconds', 0):,.0f}",
                                         ratio(s, "demands reported", "demands planted"),
                                         ratio(s, "quiet runs with a finding", "quiet runs"),
                                         str(s["another rule against the code"]), ratio(s, "pairs found", "pairs planted"),
                                         f"{s['about the change: conflict']}, {s['about the change: gap']}, "
                                         f"{s['about the change: ambiguity']}"]) + " |")
    return lines


def render_agents(rows: list[tuple]) -> list[str]:
    lines = [HEAD + "Seconds per change | The authors' four reasons found (in how many of the documents) "
                    "| Findings on the change that cannot be built | Findings on the three that can be built |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    for name, answers, runs, cost, s, _ in rows:
        lines.append("| " + " | ".join([name, str(answers), *cost_cells(runs, cost, 0), f"{cost.get('seconds', 0):,.0f}",
                                         f"{s['reasons found']} of 4: "
                                         + "; ".join(f"{reason}: {s[reason]}" for reason in REASONS),
                                         str(s["findings on the takedown"]), str(s["findings on the three others"])])
                     + " |")
    return lines


def rounds(rows: list[tuple]) -> str:
    """Return how long the rounds with 8 and with 4 answers took. Each round ran many runs at once on one server."""
    times = {}
    for _, answers, _, cost, *_ in rows:
        if cost.get("round"):
            times.setdefault(answers, []).append(cost["round"])
    text = "; ".join(f"the round{'s' if len(seconds) > 1 else ''} with {answers} answers took "
                     f"{sum(seconds) / 60:,.0f} minutes" for answers, seconds in sorted(times.items(), reverse=True))
    return text[:1].upper() + text[1:]


KINDS = (("aside found", "aside planted", "conflicts"), ("gaps found", "gaps planted", "gaps"),
         ("demands reported", "demands planted", "demands"), ("pairs found", "pairs planted", "contradictions"),
         ("reasons found", "reasons", "reasons"))  # what is planted in a set: (found, planted, its name)


def summary(sections: list[tuple[str, list[tuple]]]) -> list[str]:
    """Return two tables, one row per group of rounds: what the model was asked with 8 answers and with 4, and what was found."""
    asked = ["| Rounds | Runs | Requests, 8 and 4 | Prompt tokens, 8 and 4 | Answer tokens, 8 and 4 | Fewer with 4 "
             "| Minutes, 8 and 4 | Shorter with 4 |", "|---|---|---|---|---|---|---|---|"]
    found = ["| Rounds | Planted and found, with 8 | with 4 | Found with 8 only | with 4 only "
             "| Found where nothing may be found, with 8 | with 4 |", "|---|---|---|---|---|---|---|"]
    everything = {8: Counter(), 4: Counter()}
    for heading, rows in sections:
        whole = [row for row in rows if row[0] == "all"] or rows  # a group of evaluate.py has a row for all its sets
        items = {answers: set().union(*(row[5] for row in whole if row[1] == answers)) for answers in (8, 4)}
        totals, cells = {}, {}
        for answers in (8, 4):
            total, scores = Counter(), Counter()
            for _, _, runs, cost, s, _ in (row for row in whole if row[1] == answers):
                total.update({"runs": runs, **{key: round(cost.get(key, 0) * runs)
                                               for key in ("requests", "prompt_tokens", "completion_tokens")}})
                scores.update({key: value for key, value in s.items() if isinstance(value, int)})
            total["seconds"] = sum(cost["round"] for _, n, _, cost, *_ in rows if n == answers and cost.get("round"))
            quiet = scores["aside quiet runs"] + scores["quiet runs"]
            wrong = scores["aside quiet runs with a conflict"] + scores["quiet runs with a finding"]
            cells[answers] = (", ".join(f"{scores[hit]}/{scores[of]} {what}" for hit, of, what in KINDS if scores[of]),
                              f"{scores['findings on the three others']} on the 3 changes that can be built"
                              if scores["reasons"] else f"{wrong}/{quiet} runs" if quiet else "-")
            total.update({"found": sum(scores[hit] for hit, _, _ in KINDS), "planted": sum(scores[of] for _, of, _ in KINDS),
                          "alone": len(items[answers] - items[12 - answers]), "quiet": quiet, "wrong": wrong})
            totals[answers] = total
            everything[answers].update(total)
        asked.append(_asked(heading, totals))
        found.append(f"| {heading} | {cells[8][0]} | {cells[4][0]} | {totals[8]['alone']} | {totals[4]['alone']} "
                     f"| {cells[8][1]} | {cells[4][1]} |")
    asked.append(_asked("all of them", everything))
    found.append("| all of them | " + " | ".join(f"{everything[n]['found']}/{everything[n]['planted']}" for n in (8, 4))
                 + f" | {everything[8]['alone']} | {everything[4]['alone']} | "
                 + " | ".join(f"{everything[n]['wrong']}/{everything[n]['quiet']} runs" for n in (8, 4)) + " |")
    return [*asked, "", *found]


def _asked(heading: str, totals: dict[int, Counter]) -> str:
    """Return a row of the first table of `summary`: the requests, the tokens and the time, with 8 answers and with 4."""
    eight, four = totals[8], totals[4]

    def less(key: str) -> str:
        return f"{1 - four[key] / eight[key]:.0%}" if eight[key] and four[key] else "-"

    return (f"| {heading} | {eight['runs']:,} | {eight['requests']:,}, {four['requests']:,} "
            f"| {eight['prompt_tokens'] / 1e6:,.2f}M, {four['prompt_tokens'] / 1e6:,.2f}M "
            f"| {eight['completion_tokens'] / 1e6:,.2f}M, {four['completion_tokens'] / 1e6:,.2f}M "
            f"| {less('completion_tokens')} | {eight['seconds'] / 60:,.0f}, {four['seconds'] / 60:,.0f} "
            f"| {less('seconds')} |")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--sets", type=Path, metavar="DIR", help="write the folders of the groups under DIR, and stop")
    parser.add_argument("--agents", nargs=2, metavar=("N", "DIR"),
                        help="save the four checks of TestingTheAgents under DIR, made with N answers, as a round")
    args = parser.parse_args()
    if args.sets:
        write_sets(args.sets)
        return
    if args.agents:
        save_agents(int(args.agents[0]), Path(args.agents[1]))
        return
    sections = [(heading, evaluate_rows(group), render_evaluate) for group, (_, heading) in GROUPS.items()]
    sections.append(("A change held against the code of its project (--catalog)", catalog_rows(), render_catalog))
    sections.append(("TestingTheAgents: its four changes, at once on one server", agents_rows(), render_agents))
    sections = [section for section in sections if section[1]]
    out = ["# E57: 8 answers to every question, and 4", "",
           "Made by experiments/compare_samples.py from the saved rounds E57_*.json; one run of each spec or "
           "change unless the heading says otherwise. A conflict counts here with the doubtful ones set aside, "
           "and the rounds of one group ran one after the other, each with many runs at once on the server.", "",
           "## All rounds", "", *summary([(heading, rows) for heading, rows, _ in sections]), ""]
    for heading, rows, render in sections:
        out += [f"## {heading}", "", rounds(rows) + ".", "", *render(rows), ""]
    text = "\n".join(out) + "\n"
    (RESULTS / "E57.md").write_text(text, encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
