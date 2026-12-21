## ADDED Requirements

### Requirement: Rush vases

A rush request SHALL blow the vase at once.

#### Scenario: A rush vase is blown at once

- **WHEN** eva sends a rush request
- **THEN** `blow_vase` succeeds
- **AND** `melt_glass` is called once in the run, after `blow_vase`
