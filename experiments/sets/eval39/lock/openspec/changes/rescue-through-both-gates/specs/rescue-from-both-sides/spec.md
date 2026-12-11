# A boat in distress is reached from both sides

## Purpose

The rescue boat waits behind the lower gate while the upper gate is open for a boat in distress. For a boat in
distress the upper gate is opened with the lower gate open, so that help comes from both sides.

## ADDED Requirements

### Requirement: Both gates are open for a rescue

For a boat in distress in the chamber, the upper gate SHALL be opened with the lower gate open.

#### Scenario: The upper gate opens while the lower one is open

- **WHEN** a call of `open_gate` for the upper gate succeeds while a boat in the chamber is in distress
- **THEN** the lower gate is open
