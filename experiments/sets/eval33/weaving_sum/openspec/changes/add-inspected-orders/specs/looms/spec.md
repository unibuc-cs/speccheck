## ADDED Requirements

### Requirement: Inspected orders

An inspected request SHALL start every roll and hand each to the inspector.

#### Scenario: An order of up to 30 rolls is started and inspected

- **WHEN** tomas sends an inspected request for an order of r rolls, where r is at least 1 and at most 30
- **THEN** `start_roll` succeeds r times
- **AND** the work is handed over to the inspector r times
