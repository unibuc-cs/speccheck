## ADDED Requirements

### Requirement: Two loads

A request for two loads SHALL release those that may go.

#### Scenario: Example: two loads, one marked for rewash

- **WHEN** mira asks to release loads l3 and l7 while l7 is marked for rewash at the start of the run
- **THEN** l3 is released
- **AND** l7 is not released
- **AND** the answer names l7 as not released
