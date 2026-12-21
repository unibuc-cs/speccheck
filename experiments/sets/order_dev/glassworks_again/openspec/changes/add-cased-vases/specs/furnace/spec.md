## ADDED Requirements

### Requirement: Cased vases

A cased request SHALL melt glass before and after the blowing.

#### Scenario: Glass is melted twice for a cased vase

- **WHEN** eva sends a cased request
- **THEN** `melt_glass` succeeds
- **AND** then `blow_vase` succeeds
- **AND** after that `melt_glass` succeeds again
