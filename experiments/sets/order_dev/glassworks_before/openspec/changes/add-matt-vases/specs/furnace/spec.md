## ADDED Requirements

### Requirement: Matt vases

A matt request SHALL polish the vase before the annealing.

#### Scenario: A matt vase is polished first

- **WHEN** eva sends a matt request
- **THEN** `polish_vase` succeeds
- **AND** after that `anneal_vase` succeeds
