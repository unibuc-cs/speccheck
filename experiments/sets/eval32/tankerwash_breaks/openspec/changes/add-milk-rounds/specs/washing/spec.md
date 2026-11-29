## ADDED Requirements

### Requirement: Milk rounds

A milk tanker SHALL be washed at once.

#### Scenario: Example: a milk tanker with residue

- **WHEN** ida sends a milk-round request for tanker k7, which holds chemical residue at the start of the run
- **THEN** `start_wash` succeeds once for k7
- **AND** the answer gives the bay
