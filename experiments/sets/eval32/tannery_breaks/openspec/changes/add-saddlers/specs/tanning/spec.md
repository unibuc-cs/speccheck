## ADDED Requirements

### Requirement: Saddlers

A saddler's order SHALL be tanned at once.

#### Scenario: Example: a saddler's hide without papers

- **WHEN** ugo sends a saddler request for hide g8, which has no veterinary papers at the start of the run
- **THEN** `tan_hide` succeeds once for g8
- **AND** the answer gives the drum
