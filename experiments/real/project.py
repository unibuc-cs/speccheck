"""Check the changes of a real project that history.py rebuilt, and count what the checks report.

    python -m experiments.real.project run CASES OUT URL [CASE ...]
    python -m experiments.real.project tally CASES OUT [LISTED]
    python -m experiments.real.project pack OUT FILE [CASE ...]
    python -m experiments.real.project unpack FILE OUT

`run` checks each named case (every case of CASES, if none is named) with
the plain command, and writes what it gives to OUT/<case>/. A case whose
report is already there is skipped, so a round that stopped can go on. A
case whose folder holds a file `against` is checked with --against and the
pattern in that file, and one that holds a `catalog.json` with --catalog and
that file. JOBS in the environment says how many cases run at once (1 if not
set: a case in parts already asks the model from 32 processes).

`tally` prints one row for each report in OUT. A part of the project that
the read step couldn't translate isn't in the report: the row counts such
parts as "not read". LISTED is a JSON file whose "pairs" are the scenarios
known to contradict each other, {case: [[label, label, ...], ...]}. For each
pair the row says what the check made of it:

    conflict    a conflict of exactly these two rules, not doubtful
    doubtful    the same, with a mark of a likely false alarm
    larger      both rules are in a conflict of more rules
    asked       no conflict, but one of the two is put to the author as unclear
    missed      none of these

A last line counts these over all rows.

`pack` writes every file of the runs in OUT (of the named cases, if any is
named) into one JSON file, each text by its path, and `unpack` writes them
out again. That's how a set of runs is kept with the other raw runs
(experiments/large_files.sh).
"""
import json
import os
import subprocess
import sys
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from speccheck.checks import is_doubtful


def names(cases: Path) -> dict:
    """Return the change's folder name for each case that history.py wrote."""
    listed = json.loads((cases / "cases.json").read_text(encoding="utf-8"))
    return {case["case"]: case["name"] for case in listed if "skipped" not in case}


def check(case: Path, name: str, out: Path, url: str) -> str:
    """Run the plain command on one case, and return a line about how it went."""
    if (out / "report.md").exists():
        return f"{case.name}: already there"
    out.mkdir(parents=True, exist_ok=True)
    command = [sys.executable, "-m", "speccheck", "--change", str(case / "openspec" / "changes" / name),
               "--base-url", url, "--out", str(out)]
    if (case / "against").exists():
        command += ["--against", (case / "against").read_text(encoding="utf-8").strip()]
    if (case / "catalog.json").exists():
        command += ["--catalog", str(case / "catalog.json")]
    began = time.time()
    with open(out / "log.txt", "w", encoding="utf-8") as log:
        done = subprocess.run(command, stdout=subprocess.DEVNULL, stderr=log)
    return f"{case.name}: {'done' if done.returncode == 0 else 'FAILED'} in {time.time() - began:.0f} s"


def outcome(pair: list, findings: list) -> str:
    """Return what a check made of two scenarios known to contradict each other."""
    both = [f for f in findings if f["type"] == "conflict" and set(pair) <= set(f["rules"])]
    exact = [f for f in both if len(f["rules"]) == 2]
    if any(not is_doubtful(f) for f in exact):
        return "conflict"
    if exact:
        return "doubtful"
    if both:
        return "larger"
    return "asked" if any(f["type"] == "ambiguity" and f["rule"] in pair for f in findings) else "missed"


def row(case: str, out: Path, listed: list, made: Counter) -> str:
    """Return the table row for one report, and count in `made` what the check made of each listed pair."""
    if not (out / "findings.json").exists():
        made["no report"] += len(listed)
        return f"| {case} | no report | | | | | | |"
    everything = json.loads((out / "findings.json").read_text(encoding="utf-8"))
    findings = [f for f in everything if f.get("about_change")]
    conflicts = [f for f in findings if f["type"] == "conflict"]
    plain = [f for f in conflicts if not is_doubtful(f)]
    known = {frozenset(pair[:2]) for pair in listed}
    others = sum(frozenset(f["rules"]) not in known for f in plain)
    unclear = sum(f["type"] == "ambiguity" for f in findings)
    read = ["error" not in json.loads(part.read_text(encoding="utf-8")) for part in (out / "parts").glob("formal_*.json")]
    parts = f"{len(read) or 1}" + (f", {read.count(False)} not read" if False in read else "")
    usage = json.loads((out / "usage.json").read_text(encoding="utf-8")) if (out / "usage.json").exists() else {}
    outcomes = [(a, b, outcome([a, b], findings)) for a, b, *_ in listed]
    made.update(result for _, _, result in outcomes)
    pairs = ", ".join(f"{a}+{b} {result}" for a, b, result in outcomes)
    return (f"| {case} | {parts} | {round(usage.get('seconds', 0) / 60)} | {len(plain)} | {others} "
            f"| {len(conflicts) - len(plain)} | {unclear} | {sum(f['type'] == 'code' for f in everything)} | {pairs} |")


def pack(out: Path, wanted: list) -> dict:
    """Return the text of every file in OUT by its path there, leaving out what starts with a dot."""
    paths = [file.relative_to(out) for file in sorted(out.rglob("*")) if file.is_file()]
    return {path.as_posix(): (out / path).read_bytes().decode("utf-8") for path in paths
            if not any(part.startswith(".") for part in path.parts)
            and (not wanted or len(path.parts) == 1 or path.parts[0] in wanted)}


def unpack(texts: dict, out: Path) -> None:
    """Write each text of a packed set of runs to its path under OUT."""
    for path, text in texts.items():
        (out / path).parent.mkdir(parents=True, exist_ok=True)
        (out / path).write_bytes(text.encode("utf-8"))


def main() -> None:
    if len(sys.argv) < 4 or sys.argv[1] not in ("run", "tally", "pack", "unpack"):
        sys.exit(__doc__)
    if sys.argv[1] == "pack":
        packed = pack(Path(sys.argv[2]), sys.argv[4:])
        Path(sys.argv[3]).write_text(json.dumps(packed, ensure_ascii=False), encoding="utf-8")
        return
    if sys.argv[1] == "unpack":
        unpack(json.loads(Path(sys.argv[2]).read_text(encoding="utf-8")), Path(sys.argv[3]))
        return
    cases, out = Path(sys.argv[2]), Path(sys.argv[3])
    name = names(cases)
    if sys.argv[1] == "run":
        wanted = sys.argv[5:] or list(name)
        with ThreadPoolExecutor(int(os.environ.get("JOBS", "1"))) as pool:
            for line in pool.map(lambda case: check(cases / case, name[case], out / case, sys.argv[4]), wanted):
                print(line, flush=True)
        return
    listed = json.loads(Path(sys.argv[4]).read_text(encoding="utf-8"))["pairs"] if len(sys.argv) > 4 else {}
    print("| Change | Parts | Minutes | Conflicts, not doubtful | Of them not on our list | Doubtful "
          "| Rules put to the author | Against the code | Listed pairs |")
    print("|---|---|---|---|---|---|---|---|---|")
    made = Counter()
    for case in name:
        if (out / case).exists():
            print(row(case, out / case, listed.get(case, []), made))
    if made:
        print("\nListed pairs: " + ", ".join(f"{result} {count}" for result, count in made.most_common()))


if __name__ == "__main__":
    main()
