# The pumps open the lower gate

## Purpose

Boats that go down wait in an empty chamber until the work is back with the gates, which then open the lower gate.
With this change the pumps open the lower gate themselves as soon as the chamber is drained. For that, `open_gate` is
opened to the pumps as well as to the gates.

## ADDED Requirements

### Requirement: The pumps open the lower gate after they drained the chamber

After the pumps drained the chamber for boats that go down, the pumps SHALL open the lower gate themselves, in the
same passage.

#### Scenario: The pumps open the lower gate

- **WHEN** a call of `drain_chamber` by the pumps succeeds in a passage that takes boats down
- **THEN** a successful call of `open_gate` by the pumps for the lower gate follows it in the passage

#### Scenario: The boats leave after the gate is open

- **WHEN** a call of `release_boat` succeeds for a boat that goes down
- **THEN** a successful call of `open_gate` for the lower gate came before it in the passage
