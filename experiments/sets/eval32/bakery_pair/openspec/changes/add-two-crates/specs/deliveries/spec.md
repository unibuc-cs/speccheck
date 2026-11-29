## ADDED Requirements

### Requirement: Two crates

A request for two crates SHALL dispatch those that may go.

#### Scenario: Example: two crates, one under recall

- **WHEN** pia asks to dispatch crates c4 and c9 while c9 is under recall at the start of the run
- **THEN** c4 is dispatched
- **AND** c9 is not dispatched
- **AND** the answer names c9 as not dispatched
