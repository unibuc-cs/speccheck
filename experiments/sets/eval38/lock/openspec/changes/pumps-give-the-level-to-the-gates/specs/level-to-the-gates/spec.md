# The gates open as soon as the water is level

## Purpose

When the chamber is full, the work goes back from the pumps to the keeper, who passes it to the gates. On a busy day
the boats wait for that. When the chamber is level with the water above, the pumps pass the work to the gates
themselves, and the gates open the upper gate.

## ADDED Requirements

### Requirement: The gates open as soon as the water is level

After a call of `fill_chamber` succeeded, the pumps SHALL pass the work to the gates.

#### Scenario: The pumps pass the work to the gates

- **WHEN** a call of `fill_chamber` by the pumps succeeds
- **THEN** the pumps pass the work to the gates
- **AND** the gates make their next move later in the same passage

#### Scenario: The upper gate opens after the water is level

- **WHEN** the gates get the work from the pumps after a call of `fill_chamber` succeeded
- **THEN** the gates make a successful call of `open_gate` for the upper gate
