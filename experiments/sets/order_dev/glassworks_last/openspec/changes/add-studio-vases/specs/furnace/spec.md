## ADDED Requirements

### Requirement: Studio vases

A studio request SHALL end with the polishing.

#### Scenario: A studio run ends with polishing

- **WHEN** eva sends a studio request
- **THEN** `anneal_vase` succeeds
- **AND** then `polish_vase` succeeds as the last call of the run
