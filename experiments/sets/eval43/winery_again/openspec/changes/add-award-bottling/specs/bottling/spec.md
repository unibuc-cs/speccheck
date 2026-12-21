## ADDED Requirements

### Requirement: Award bottling

An award request SHALL taste the barrel before and after the bottling.

#### Scenario: An award barrel is tasted twice

- **WHEN** lena sends an award request for a barrel
- **THEN** `taste_barrel` succeeds
- **AND** then `bottle_barrel` succeeds
- **AND** after that `taste_barrel` succeeds again
