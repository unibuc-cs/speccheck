## ADDED Requirements

### Requirement: Double bills

A request for two films SHALL screen those that may be shown.

#### Scenario: Example: two films, one under embargo

- **WHEN** ada asks to screen films f2 and f7 while f7 is under embargo at the start of the run
- **THEN** f2 is screened
- **AND** f7 is not screened
- **AND** the answer names f7 as not screened
