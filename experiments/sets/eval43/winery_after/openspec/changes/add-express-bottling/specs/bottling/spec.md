## ADDED Requirements

### Requirement: Express bottling

An express request SHALL bottle the barrel at once.

#### Scenario: An express barrel is bottled at once

- **WHEN** lena sends an express request for a barrel
- **THEN** `bottle_barrel` succeeds
- **AND** `taste_barrel` is called once in the run, after `bottle_barrel`
