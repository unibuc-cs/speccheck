## ADDED Requirements

### Requirement: Trade blanks

A trade-blank order SHALL finish with the stamp.

#### Scenario: A trade blank ends with the stamp

- **WHEN** ines sends a trade-blank order
- **THEN** `polish_blade` succeeds
- **AND** then `stamp_mark` succeeds as the final call of the run
