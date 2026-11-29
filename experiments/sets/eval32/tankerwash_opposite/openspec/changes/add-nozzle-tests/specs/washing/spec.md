## ADDED Requirements

### Requirement: Nozzle tests

A nozzle test SHALL leave no record.

#### Scenario: A nozzle-test run writes no record

- **WHEN** a call of `start_wash` succeeds in a nozzle-test run
- **THEN** the run writes no wash record
