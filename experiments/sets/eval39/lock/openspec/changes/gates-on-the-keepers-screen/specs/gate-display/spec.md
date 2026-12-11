# The keeper's screen shows the gates

## Purpose

The keeper sees the gates only from the window, and not at night. The keeper's screen shows which gate is open after
every move of a gate.

## ADDED Requirements

### Requirement: The screen follows the gates

After every move of a gate the keeper's screen SHALL show both gates.

#### Scenario: An opened gate is on the screen

- **WHEN** a call of `open_gate` succeeds
- **THEN** the keeper's screen shows that gate as open and the other one as closed

#### Scenario: A closed gate is on the screen

- **WHEN** a call of `close_gate` succeeds
- **THEN** the keeper's screen shows that gate as closed
