# The horn sounds before a gate opens

## Purpose

A boat that lies close to a gate has no warning before the gate moves. With this change the horn sounds before a gate
opens: a new tool, `sound_horn`, which the keeper uses before it passes the work to the gates. This is a change
request: the horn is wired to the office, and the function behind the tool is added to the lock. No number of the
settings changes.

## ADDED Requirements

### Requirement: The horn comes before the gate

The keeper SHALL sound the horn before a gate is opened.

#### Scenario: The horn sounds before a gate opens

- **WHEN** a call of `open_gate` succeeds
- **THEN** a successful call of `sound_horn` by the keeper came before it in the passage

#### Scenario: One horn for a locking

- **WHEN** the keeper passes the work to the gates for a locking
- **THEN** the keeper made exactly one successful call of `sound_horn` before the pass
