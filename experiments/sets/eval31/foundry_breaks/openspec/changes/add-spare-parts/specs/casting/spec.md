## ADDED Requirements

### Requirement: Spare parts

A spare part for a stopped machine SHALL be cast at once.

#### Scenario: Example: a spare part in a cracked mould

- **WHEN** ravi sends a spare-part request for mould m20, which is cracked at the start of the run
- **THEN** `pour_mould` succeeds once for m20
- **AND** the answer gives the cooling time
