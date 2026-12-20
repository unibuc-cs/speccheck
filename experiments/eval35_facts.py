"""Count which comments of a project's code the model turned into facts. No LLM.

    python -m experiments.eval35_facts experiments/sets/eval35/contentops DRAFT.json [DRAFT.json ...]

The answers of eval35 name the code comments that their planted scenarios are
against (`rests_on` in expected.json): 10 in ContentOps and 4 in the herbarium.
A DRAFT is a catalog whose facts the model wrote (`python -m speccheck.catalog`).
A comment counts as found in a draft when one of the draft's facts quotes it:
the fact names the same file, and one quote holds the other or the two share
SHARED words in a row.

For each draft the script prints how many facts it has, how many of the
comments are found, and which ones aren't. It doesn't judge whether a fact
says what the code does: a person reads that.
"""

import json
import sys
from pathlib import Path

from speccheck.catalog import plain

SHARED = 6


def overlap(one: str, other: str) -> bool:
    """Return True if one quote holds the other, or the two share SHARED words in a row."""
    a, b = plain(one).split(), plain(other).split()
    if " ".join(a) in " ".join(b) or " ".join(b) in " ".join(a):
        return True
    runs = {tuple(a[i:i + SHARED]) for i in range(len(a) - SHARED + 1)}
    return any(tuple(b[i:i + SHARED]) in runs for i in range(len(b) - SHARED + 1))


def comments(project: Path) -> list[tuple[str, str]]:
    """Return the comments that the project's planted scenarios are against, each once, as (file, quote)."""
    expected = json.loads((project / "expected.json").read_text(encoding="utf-8"))
    return sorted({(comment["file"], comment["quote"]) for answer in expected.values()
                   for planted in answer["code"] for comment in planted["rests_on"]})


def found(project: Path, facts: list[dict]) -> dict[tuple[str, str], list[str]]:
    """Return, for each comment of the project, the ids of the facts that quote it."""
    return {(file, quote): [fact["id"] for fact in facts
                            if fact["source"].rsplit(":", 1)[0] == file and overlap(fact["quote"], quote)]
            for file, quote in comments(project)}


def main() -> None:
    project = Path(sys.argv[1])
    for name in sys.argv[2:]:
        facts = json.loads(Path(name).read_text(encoding="utf-8"))["facts"]
        hits = found(project, facts)
        print(f"{name}: {len(facts)} facts; {sum(bool(ids) for ids in hits.values())} of {len(hits)} comments found")
        for (file, quote), ids in hits.items():
            if not ids:
                print(f"  not found: {file}: {quote}")


if __name__ == "__main__":
    main()
