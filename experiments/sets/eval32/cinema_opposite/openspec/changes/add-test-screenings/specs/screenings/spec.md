## ADDED Requirements

### Requirement: Test screenings

A test screening SHALL leave no record.

#### Scenario: A test run writes no record

- **WHEN** a call of `start_screening` succeeds in a test run
- **THEN** the run writes no screening record
