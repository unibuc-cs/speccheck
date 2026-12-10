# The lower gate is worked from the pump house

## Purpose

When boats go down, the gates wait for the pumps, open the lower gate and close it again, and the work goes back and
forth. With this change the lower gate is worked from the pump house when boats go down: the pumps open it when the
chamber is drained, and close it when the boats are out. In `office.py`, `open_gate` names the pumps next to the
gates. No other tool is opened to another role, and no number changes.

## ADDED Requirements

### Requirement: The pumps open the lower gate

After the pumps drained the chamber for boats that go down, the pumps SHALL open the lower gate.

#### Scenario: The gate is opened from the pump house

- **WHEN** a call of `drain_chamber` by the pumps succeeds in a passage that takes boats down
- **THEN** a successful call of `open_gate` by the pumps for the lower gate follows it in the passage

### Requirement: The pumps close the lower gate

When the boats have left the chamber, the pumps SHALL close the lower gate again.

#### Scenario: The gate is closed from the pump house

- **WHEN** the last boat of a passage that takes boats down has left the chamber
- **THEN** a successful call of `close_gate` by the pumps for the lower gate follows in the passage
