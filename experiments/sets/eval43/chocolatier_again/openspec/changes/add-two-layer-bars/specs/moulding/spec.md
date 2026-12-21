## ADDED Requirements

### Requirement: Two-layer bars

A two-layer request SHALL temper chocolate before and after the filling.

#### Scenario: Two-layer chocolate is tempered twice

- **WHEN** mia sends a two-layer request
- **THEN** `temper_chocolate` succeeds
- **AND** then `fill_moulds` succeeds
- **AND** after that `temper_chocolate` succeeds again
