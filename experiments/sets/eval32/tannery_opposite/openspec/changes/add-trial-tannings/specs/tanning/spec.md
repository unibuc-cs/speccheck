## ADDED Requirements

### Requirement: Trial tannings

A trial tanning SHALL leave no record.

#### Scenario: A trial run writes no record

- **WHEN** a call of `tan_hide` succeeds in a trial run
- **THEN** the run writes no tanning record
