"""experiments/compare_samples.py: the groups of sets it compares, and how it reads a report of TestingTheAgents."""

import json
from pathlib import Path

from experiments.compare_samples import GROUPS, REASONS, SETS, TAKEDOWN, reported


def test_each_group_names_sets_that_exist():
    """Every set of a group is a folder of specs with their expected findings; the sizes are those of research.md."""
    sizes = {group: sum(len(list((SETS / name).glob("*/expected.json"))) for name in sets)
             for group, (sets, _) in GROUPS.items()}
    assert all(any((SETS / name).glob("*/expected.json")) for sets, _ in GROUPS.values() for name in sets)
    assert sizes == {"kiro": 0, "single": 413, "changes": 125, "wholerun": 227, "real": 90}
    assert len(list(Path("specs").glob("*/expected.json"))) == 4  # the group "kiro" is the examples of specs/


def test_the_four_reasons_are_read_off_the_saved_report():
    """On the saved check of the change that cannot be built, each of the authors' reasons has its finding.

    experiments/TestingAgents/README.md tells the same: 9 findings, which hold all four reasons.
    """
    findings = json.loads(Path("experiments/TestingAgents", TAKEDOWN, "findings.json").read_text(encoding="utf-8"))
    mine = reported(findings)
    assert len(mine) == 9
    assert {reason: [finding.get("parts") for finding in mine if test(finding)] for reason, test in REASONS.items()} == {
        "two contracts on one function": ["17/24"],
        "a takedown without an approval": [None],
        "the batch against the budget": ["8/24", "2/24"],
        "the hand-over, against the code": ["24/24", "6/24"],
    }
