"""Tests for the command (cli.py): one spec through the three stages, what it refuses, and the saved examples.

The saved examples of the repository are checked again from their saved formal models. No LLM, no GPU.
"""

import json
import sys
from pathlib import Path

import pytest

from speccheck import cli
from speccheck.explain import EXPLAIN_SYSTEM, JUDGE_SYSTEM
from speccheck.formalize import FACTS_SYSTEM, FORMALIZE_SYSTEM, READ_SYSTEM
from speccheck.probe import READINGS_SYSTEM

from shared import symbols

ROOT = Path(__file__).parent.parent
ALARM = "WHEN the door opens THEN the alarm sounds"
SILENT = "WHEN the door opens THEN the alarm stays silent"
DEMANDS = {"R1": "alarm_sounds", "R2": "(not alarm_sounds)"}


class Model:
    """A stand-in for cli.LLM that reads the spec as two rules that clash, and words every finding.

    It finds no scenario worth showing, and adds up what it was asked, as llm.LLM does.
    """

    def __init__(self, base_url, model, reasoning):
        self.model, self.usage = "stand-in", {"requests": 0, "prompt_tokens": 0, "completion_tokens": 0}

    def ask(self, system, user, schema, samples=1, temperature=0.0, max_tokens=4096):
        self.usage["requests"] += 1
        worded = {"situation": "as proven", "title": "The alarm sounds and stays silent",
                  "explanation": "Both at once.", "option_a": "Leave it.", "option_b": "Say which of the two holds."}
        if system.startswith(READ_SYSTEM):
            return [{"rules": [{"id": "R1", "text": ALARM, "trigger": "door_opened"},
                               {"id": "R2", "text": SILENT, "trigger": "door_opened"}],
                     "symbols": symbols("door_opened", "alarm_sounds", events=("door_opened",))}]
        if system.startswith(FORMALIZE_SYSTEM):  # a translation, or a restatement for a link
            rule_id = user.split("Requirement ")[1].split(":")[0]
            return [{"reading": "", "antecedent": "door_opened", "consequent": DEMANDS[rule_id]}] * samples
        if system == FACTS_SYSTEM:
            return [{"facts": []}] * samples
        if system == READINGS_SYSTEM:
            return [{"readings": []}]
        if system in (EXPLAIN_SYSTEM, JUDGE_SYSTEM):
            return [{**worded, "surprise": 0}] if system == JUDGE_SYSTEM else [worded]
        return []  # a question of probe.py: no answer


def test_a_spec_goes_through_the_three_stages(tmp_path, monkeypatch, capsys):
    spec, out = tmp_path / "door" / "requirements.md", tmp_path / "out"
    spec.parent.mkdir()
    spec.write_text(f"# Door\n\n1. {ALARM}\n2. {SILENT}\n", encoding="utf-8")
    monkeypatch.setattr(cli, "LLM", Model)
    monkeypatch.setattr(sys, "argv", ["speccheck", str(spec), "--base-url", "http://stand-in/v1", "--out", str(out)])
    cli.main()
    assert sorted(file.name for file in out.iterdir()) == ["findings.json", "formal.json", "report.md", "usage.json"]
    report = (out / "report.md").read_text(encoding="utf-8")
    assert capsys.readouterr().out.strip() == report.strip()
    # Stage 1: the spec as logic.
    formal = json.loads((out / "formal.json").read_text(encoding="utf-8"))
    assert [(rule["id"], rule["status"], rule["consequent"]) for rule in formal["rules"]] == [
        ("R1", "accepted", "alarm_sounds"), ("R2", "accepted", "(not alarm_sounds)")]
    # Stage 2 is what the solver proved, and stage 3 the model's words about it.
    findings = json.loads((out / "findings.json").read_text(encoding="utf-8"))
    (conflict,) = [finding for finding in findings if finding["type"] == "conflict"]
    assert (conflict["rules"], conflict["when"]) == (["R1", "R2"], {"door_opened": True})
    assert conflict["title"] == "The alarm sounds and stays silent"
    assert report.startswith("# Requirements analysis: door\n\n2 requirements analysed: 1 conflict(s)")
    assert "## 1. Conflict: The alarm sounds and stays silent\n\nBoth at once." in report
    assert "*Proven:* Requirements R1, R2 cannot all be obeyed in this situation:\n- TRUE: door_opened" in report
    usage = json.loads((out / "usage.json").read_text(encoding="utf-8"))
    assert usage["requests"] > 4 and set(usage) == {"requests", "prompt_tokens", "completion_tokens", "seconds"}


CHANGE = str(ROOT / "specs" / "auth_change" / "openspec" / "changes" / "admin-never-locked")
SPEC = str(ROOT / "specs" / "order" / "requirements.md")
REFUSED = {
    "nothing to check": ([], "give a spec file, or --change with an OpenSpec change folder"),
    "examples without a change": ([SPEC, "--examples", "^Example:"], "--examples and --against go with --change"),
    "a catalog without a change": ([SPEC, "--catalog", "catalog.json"],
                                   "--catalog goes with --change, and it needs the LLM: give --base-url"),
    "no regular expression": (["--change", CHANGE, "--examples", "("], "--examples: '(' is not a regular expression"),
    "a review without a model": ([SPEC, "--review"], "--review needs the LLM: give --base-url"),
    "neither a model nor a saved one": ([SPEC], "give --base-url (to formalize with the LLM) or --formal (to reuse "
                                                "a formal.json)"),
}


@pytest.mark.parametrize("case", REFUSED)
def test_the_command_says_what_it_refuses(tmp_path, monkeypatch, capsys, case):
    options, refusal = REFUSED[case]
    monkeypatch.setattr(sys, "argv", ["speccheck", *options, "--out", str(tmp_path / "out")])
    with pytest.raises(SystemExit) as stopped:
        cli.main()
    assert stopped.value.code == 2
    assert f"speccheck: error: {refusal}" in capsys.readouterr().err
    assert not (tmp_path / "out" / "report.md").exists()


# The saved examples that README.md and GUIDE.md quote. Each maps the folder with its saved formal.json and
# findings.json to the spec or change that's checked, followed by the options it's checked with.
SETS, HERE = "experiments/sets/", "experiments/examples/"
RUNS = ("--whole-run", "--examples", "^Example:")
SAVED = {
    "specs/order": ["specs/order/requirements.md"],
    "specs/delete_property": ["specs/delete_property/requirements.md"],
    "specs/auth_openspec": ["specs/auth_openspec/spec.md"],
    "specs/auth_change": ["specs/auth_change/openspec/changes/admin-never-locked"],
    HERE + "delete_property_links": [HERE + "delete_property_links/requirements.md"],
    HERE + "topup_reading": [HERE + "topup_reading/spec.md"],
    HERE + "parcels_cross": [SETS + "eval20/parcels_cross/openspec/changes/add-express-shipping", *RUNS],
    HERE + "parcels_clean": [SETS + "eval20/parcels_clean/openspec/changes/add-returns", *RUNS],
    HERE + "parcels_twins": [SETS + "eval20/parcels_twins/openspec/changes/add-batch-limit", *RUNS],
    HERE + "hotel_chain": [SETS + "eval22/hotel_chain/openspec/changes/add-late-arrivals", *RUNS],
    HERE + "mint_sum": [SETS + "eval33/mint_sum/openspec/changes/add-assayed-batches", "--examples", "^Example:"],
    HERE + "marathon_mixed": [SETS + "mixed/marathon_mixed/openspec/changes/rules-for-next-season"],
    HERE + "visitors_removed": [SETS + "change_dev/visitors_gap/openspec/changes/visitors-gap"],
}


def _proven(finding: dict) -> str:
    """Return what the solver proved in one finding, without the model's words, as JSON so that the proofs sort."""
    proof = {
        "type": finding["type"],
        "rules": finding.get("rules", [finding.get("rule", "")]),  # an ambiguity has one "rule"
        "quiet": bool(finding.get("quiet")),
        "opened_by": finding.get("opened_by", []),
        "depends_on_reading": sorted(finding.get("depends_on_reading", {})),  # the rules, not the readings' words
        "facts": finding.get("facts", []),
        "doubted_by": bool(finding.get("doubted_by")),  # whether it's doubted, not by what
        "simultaneous_events": bool(finding.get("simultaneous_events")),  # whether it needs two at once, not which
        "beyond_example": finding.get("beyond_example", []),
        "about_change": finding.get("about_change"),
        "when": finding.get("when"),
    }
    return json.dumps(proof, sort_keys=True)


@pytest.mark.parametrize("folder", SAVED)
def test_a_saved_example_gives_its_saved_findings(folder, tmp_path, monkeypatch, capsys):
    """A saved formal model, checked again, gives its saved findings, except the scenarios the model chose to show."""
    checked, *options = SAVED[folder]
    monkeypatch.chdir(ROOT)
    monkeypatch.setattr(sys, "argv", ["speccheck", *(["--change"] if "/openspec/changes/" in checked else []), checked,
                                      *options, "--formal", f"{folder}/formal.json", "--out", str(tmp_path)])
    cli.main()

    def proven(file: Path) -> list[str]:
        return sorted(_proven(finding) for finding in json.loads(file.read_text(encoding="utf-8"))
                      if finding["type"] != "scenario")

    assert proven(tmp_path / "findings.json") == proven(ROOT / folder / "findings.json")
