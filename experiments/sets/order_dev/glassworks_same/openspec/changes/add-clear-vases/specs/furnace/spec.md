## ADDED Requirements

### Requirement: Clear vases

A clear request SHALL melt the glass and then blow the vase.

#### Scenario: A clear vase is melted, then blown

- **WHEN** eva sends a clear request
- **THEN** `melt_glass` succeeds
- **AND** after that `blow_vase` succeeds
