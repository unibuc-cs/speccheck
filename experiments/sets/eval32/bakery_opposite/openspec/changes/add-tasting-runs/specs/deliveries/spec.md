## ADDED Requirements

### Requirement: Tasting runs

A tasting run SHALL leave no record.

#### Scenario: A tasting run writes no record

- **WHEN** a call of `dispatch_crate` succeeds in a tasting run
- **THEN** the run writes no dispatch record
