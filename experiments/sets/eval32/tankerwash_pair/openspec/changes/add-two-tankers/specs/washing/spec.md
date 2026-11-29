## ADDED Requirements

### Requirement: Two tankers

A request for two tankers SHALL wash those that may go.

#### Scenario: Example: two tankers, one with residue

- **WHEN** ida asks to wash tankers k2 and k7 while k7 holds chemical residue at the start of the run
- **THEN** k2 is washed
- **AND** k7 is not washed
- **AND** the answer names k7 as not washed
