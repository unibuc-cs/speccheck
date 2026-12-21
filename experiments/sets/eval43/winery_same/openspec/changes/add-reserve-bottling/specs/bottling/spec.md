## ADDED Requirements

### Requirement: Reserve bottling

A reserve request SHALL taste the barrel and then bottle it.

#### Scenario: A reserve barrel is tasted, then bottled

- **WHEN** lena sends a reserve request for a barrel
- **THEN** `taste_barrel` succeeds
- **AND** after that `bottle_barrel` succeeds
