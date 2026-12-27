"""Tests for experiments/real/project.py: the row that the tally prints for one report. No LLM, no GPU."""

import json
from collections import Counter

from experiments.real.project import row


def test_the_row_says_how_many_parts_were_not_read(tmp_path):
    (tmp_path / "parts").mkdir()
    (tmp_path / "parts" / "formal_01.json").write_text(json.dumps({"rules": []}), encoding="utf-8")
    (tmp_path / "parts" / "formal_02.json").write_text(json.dumps({"error": "no valid JSON"}), encoding="utf-8")
    findings = [{"type": "conflict", "rules": ["R1", "R2"], "about_change": True},
                {"type": "conflict", "rules": ["R1", "R3"], "about_change": True, "apart_in_words": True}]
    (tmp_path / "findings.json").write_text(json.dumps(findings), encoding="utf-8")
    made = Counter()

    line = row("case", tmp_path, [["R1", "R2"], ["R4", "R5"]], made)

    assert line == "| case | 2, 1 not read | 0 | 1 | 0 | 1 | 0 | 0 | R1+R2 conflict, R4+R5 missed |"
    assert made == {"conflict": 1, "missed": 1}
