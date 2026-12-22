## ADDED Requirements

### Requirement: Bulk sacks

A bulk request SHALL end with the packing.

#### Scenario: A bulk run ends with packing

- **WHEN** mira sends a bulk request
- **THEN** `taste_tea` succeeds
- **AND** then `pack_tea` succeeds
- **AND** `pack_tea` is the last thing the run does
