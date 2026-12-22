## ADDED Requirements

### Requirement: Archive reams

An archive order SHALL test the ream and then ship it.

#### Scenario: An archive ream is tested, then shipped

- **WHEN** kofi sends an archive order for a ream
- **THEN** `test_strength` succeeds
- **AND** later `ship_ream` succeeds
