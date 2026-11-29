## ADDED Requirements

### Requirement: Intensive care

Intensive care SHALL get its load at once.

#### Scenario: Example: intensive care asks for a load marked for rewash

- **WHEN** mira sends an intensive-care request for load l7, which is marked for rewash at the start of the run
- **THEN** `release_load` succeeds once for l7
- **AND** the answer gives the trolley
