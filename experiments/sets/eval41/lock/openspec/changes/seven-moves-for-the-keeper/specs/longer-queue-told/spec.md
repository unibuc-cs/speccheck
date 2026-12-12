# The keeper can tell a longer queue

## Purpose

When the chamber is full and many boats wait, the keeper runs out of moves before every boat is told. With this change
the keeper may make 7 moves in a passage instead of 5 (`moves.keeper` in `settings.py`).

## ADDED Requirements

### Requirement: Each waiting boat gets a red light

When the chamber is full and 6 boats wait below the lock, the keeper SHALL show each of them a red light, in the
passage.

#### Scenario: 6 red lights

- **WHEN** the chamber is full and 6 boats wait below the lock
- **THEN** the keeper makes 6 successful calls of `set_light` that show a red light, in the passage
