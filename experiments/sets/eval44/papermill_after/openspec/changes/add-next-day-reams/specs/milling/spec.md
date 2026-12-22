## ADDED Requirements

### Requirement: Next-day reams

A next-day order SHALL ship the ream at once.

#### Scenario: A next-day ream ships at once

- **WHEN** kofi sends a next-day order for a ream
- **THEN** `ship_ream` succeeds
- **AND** `test_strength` is called exactly once in the run, later than `ship_ream`
