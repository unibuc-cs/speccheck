# The seals of the gates are looked at every morning

## Purpose

A worn seal of a gate is found only when the chamber loses water. With this change the seals of both gates are looked
at before the first passage of the day.

## ADDED Requirements

### Requirement: The seals are inspected before the first passage

Before the first passage of a day the inspector SHALL inspect the seals of both gates. A gate with a worn seal MUST
NOT be opened.

#### Scenario: Both gates are inspected

- **WHEN** the first passage of a day begins
- **THEN** the inspector makes a successful call of `inspect_seals` for the upper gate and one for the lower gate
- **AND** no call of `open_gate` succeeds before these two calls

#### Scenario: A worn seal stops the passage

- **WHEN** a call of `inspect_seals` reports a worn seal
- **THEN** no call of `open_gate` succeeds in the passage
