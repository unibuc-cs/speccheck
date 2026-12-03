"""Tests for the text of a rule that carries a scenario's label: it is the document's (formalize._scenario_texts).
No LLM, no GPU.
"""

from speccheck.formalize import _read, _scenario_texts

DOCUMENT = """# horn Specification

### Requirement: Horn
A run SHALL sound the horn rarely.

#### Scenario R1: Horn limit
- **WHEN** a call of `sound_horn` succeeds in a run
- **THEN** `sound_horn` succeeds at most 12 times in that run

#### Scenario R2: Keeper
- **WHEN** the horn sounds at night
- **THEN** the system alerts the keeper

A note that belongs to no scenario SHALL not become part of one.

### Requirement: Lamp
The lamp SHALL be looked after.

#### Scenario R3: Lamp
- **WHEN** the lamp fails

- **THEN** the system writes these lines:
```
# lamp failed
```
"""

LIMIT = "WHEN a call of sound_horn succeeds in a run THEN sound_horn succeeds at most 12 times in that run"


def test_the_words_of_a_scenario_are_its_lines_without_the_marks():
    assert _scenario_texts(DOCUMENT)["R1"] == LIMIT


def test_a_scenario_ends_before_a_paragraph_of_its_own():
    assert _scenario_texts(DOCUMENT)["R2"] == "WHEN the horn sounds at night THEN the system alerts the keeper"


def test_an_empty_line_inside_the_list_and_a_code_block_stay_in_the_scenario():
    assert _scenario_texts(DOCUMENT)["R3"] == "WHEN the lamp fails THEN the system writes these lines: # lamp failed"


def test_a_document_without_labels_gives_nothing():
    plain = "### Requirement: Horn\nThe system SHALL ...\n\n#### Scenario: Horn limit\n- **WHEN** ...\n"
    assert _scenario_texts(plain) == {}
    assert _scenario_texts("R1: WHEN the horn sounds THEN ...") == {}


class FakeLLM:
    """A model that copies the sentence of a requirement where it is asked for the scenario."""

    def ask(self, system, user, schema, samples=1, temperature=0.0, max_tokens=4096):
        symbol = {"name": "horn_sounded", "sort": "Bool", "values": [], "description": "the horn sounded", "event": True}
        return [{"symbols": [symbol],
                 "rules": [{"id": "R1", "text": "A run SHALL sound the horn rarely.", "trigger": ""},
                           {"id": "R2", "text": "A run SHALL sound the horn rarely.", "trigger": "horn_sounded"},
                           {"id": "S1", "text": "The lamp SHALL be looked after.", "trigger": ""}]}]


def test_the_read_step_takes_the_words_of_a_labelled_rule_from_the_document():
    rules, _ = _read(FakeLLM(), DOCUMENT, 0.0)
    assert [(rule["id"], rule["text"]) for rule in rules] == [
        ("R1", LIMIT),
        ("R2", "WHEN the horn sounds at night THEN the system alerts the keeper"),
        ("S1", "The lamp SHALL be looked after.")]   # no scenario has this label: the model's words stay
    assert rules[1]["trigger"] == "horn_sounded"


def test_the_read_step_leaves_a_plain_document_as_the_model_read_it():
    rules, _ = _read(FakeLLM(), "R1: WHEN ... R2: WHEN ...", 0.0)
    assert [rule["text"] for rule in rules][:2] == ["A run SHALL sound the horn rarely."] * 2
