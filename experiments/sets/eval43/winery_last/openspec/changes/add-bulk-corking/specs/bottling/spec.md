## ADDED Requirements

### Requirement: Bulk corking

A bulk request SHALL end with the corking.

#### Scenario: A bulk run ends with corking

- **WHEN** lena sends a bulk request
- **THEN** `fill_bottles` succeeds
- **AND** then `cork_bottles` succeeds as the last call of the run
