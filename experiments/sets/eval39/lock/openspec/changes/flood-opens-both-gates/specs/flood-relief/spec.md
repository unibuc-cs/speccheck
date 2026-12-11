# Both gates open in a flood

## Purpose

When the river floods, the water rises behind the closed upper gate until it runs over the bank. While the flood alarm
sounds, the lower gate is opened with the upper gate open, so that the river runs through the chamber.

## ADDED Requirements

### Requirement: The river runs through the chamber in a flood

While the flood alarm sounds, the lower gate SHALL be opened with the upper gate open.

#### Scenario: The lower gate opens while the upper one is open

- **WHEN** a call of `open_gate` for the lower gate succeeds while the flood alarm sounds
- **THEN** the upper gate is open
