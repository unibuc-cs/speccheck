"""Tests for the count of answers that `speccheck --samples N` sets. No LLM, no GPU.

formalize(samples=N) draws N answers for every request whose answers are counted, in every step.
A check also writes what it asked of the model (usage.json).
"""

import json
import sys

import pytest

from speccheck import cli
from speccheck import formalize as formalize_module
from speccheck.formalize import FACTS_SYSTEM, FORMALIZE_SYSTEM, READ_SYSTEM, formalize
from speccheck.probe import READINGS_SYSTEM

from shared import symbols

ALARM = "WHEN the door opens THEN the alarm sounds"
LIGHT = "WHEN the door opens THEN the hall light is switched on"
READ = {"rules": [{"id": "R1", "text": ALARM, "trigger": "door_opened"},
                  {"id": "R2", "text": LIGHT, "trigger": "door_opened"}],
        "symbols": symbols("door_opened", "alarm_sounds", "hall_light_on", events=("door_opened",))}
DEMANDS = {"R1": "alarm_sounds", "R2": "hall_light_on"}
QUESTIONS = ("ask_about_each_rule", "ask_part_of_count", "ask_demands_together", "ask_conditions_together",
             "ask_demand_meets_condition", "ask_same_thing", "ask_clash_in_words")


class Recorder:
    """A stand-in for llm.LLM that answers the read and the translations, and notes how many answers are asked for."""

    def __init__(self):
        self.requests = []  # (which prompt, how many answers)

    def ask(self, system, user, schema, samples=1, temperature=0.0, max_tokens=4096):
        if system.startswith(READ_SYSTEM):
            self.requests.append(("read", samples))
            return [READ]
        if system == READINGS_SYSTEM:
            self.requests.append(("readings", samples))
            return [{"readings": []}]
        if system.startswith(FORMALIZE_SYSTEM):  # a translation, or a restatement for a link
            self.requests.append(("translate", samples))
            rule_id = user.split("Requirement ")[1].split(":")[0]
            return [{"reading": "", "antecedent": "door_opened", "consequent": DEMANDS[rule_id]}] * samples
        if system == FACTS_SYSTEM:
            self.requests.append(("facts", samples))
            return [{"facts": []}] * samples
        self.requests.append(("question", samples))  # a question of probe.py
        return []


@pytest.mark.parametrize("samples", [4, 8])
def test_every_counted_request_draws_the_count_that_is_set(samples):
    llm = Recorder()
    formalize(llm, "the document", samples=samples)
    counted = [(which, n) for which, n in llm.requests if which not in ("read", "readings")]
    # Translations, facts and questions are each asked for `samples` answers.
    assert {which for which, _ in counted} == {"translate", "facts", "question"}
    assert {n for _, n in counted} == {samples}
    # The read and the other readings are one answer each, whatever the count.
    assert {n for which, n in llm.requests if which in ("read", "readings")} == {1}


def test_the_count_is_8_unless_another_is_set():
    llm = Recorder()
    formalize(llm, "the document")
    assert {n for which, n in llm.requests if which not in ("read", "readings")} == {8}


def test_formalize_gives_its_count_to_each_question_of_probe_py(monkeypatch):
    given = {}
    for name in QUESTIONS:
        monkeypatch.setattr(formalize_module, name,
                            lambda *args, _name=name, **kwargs: given.__setitem__(_name, kwargs.get("samples")))
    formalize(Recorder(), "the document", samples=4)
    assert given == {name: 4 for name in QUESTIONS}


class Connection(Recorder):
    """A Recorder in the place of cli.LLM that also adds up what it's asked, as llm.LLM does (LLM.usage).

    Each prompt counts as 10 tokens and each answer as 5.
    """

    def __init__(self, base_url, model, reasoning):
        super().__init__()
        self.model = "stand-in"
        self.usage = {"requests": 0, "prompt_tokens": 0, "completion_tokens": 0}

    def ask(self, *args, **kwargs):
        answers = super().ask(*args, **kwargs)
        self.usage["requests"] += 1
        self.usage["prompt_tokens"] += 10
        self.usage["completion_tokens"] += 5 * len(answers)
        return answers


def test_a_check_writes_what_it_asked_of_the_model(tmp_path, monkeypatch, capsys):
    spec = tmp_path / "spec.md"
    spec.write_text(f"# Door\n\n1. {ALARM}\n2. {LIGHT}\n", encoding="utf-8")
    monkeypatch.setattr(cli, "LLM", Connection)

    def usage(samples: int) -> dict:
        out = tmp_path / f"out{samples}"
        monkeypatch.setattr(sys, "argv", ["speccheck", str(spec), "--base-url", "http://stand-in/v1",
                                          "--samples", str(samples), "--out", str(out)])
        cli.main()
        said = capsys.readouterr().err
        written = json.loads((out / "usage.json").read_text(encoding="utf-8"))
        assert f"{written['requests']} requests to the model" in said
        return written

    eight, four = usage(8), usage(4)
    assert set(eight) == {"requests", "prompt_tokens", "completion_tokens", "seconds"}
    # The same requests with the same prompts. Fewer answers, but more than half as many: some requests want one answer.
    assert (four["requests"], four["prompt_tokens"]) == (eight["requests"], eight["prompt_tokens"])
    assert eight["completion_tokens"] / 2 < four["completion_tokens"] < eight["completion_tokens"]
    # A saved formal model is checked without the model: nothing is asked, and no usage.json is written.
    out = tmp_path / "saved"
    monkeypatch.setattr(sys, "argv", ["speccheck", str(spec), "--formal", str(tmp_path / "out8" / "formal.json"),
                                      "--out", str(out)])
    cli.main()
    assert (out / "report.md").exists() and not (out / "usage.json").exists()
