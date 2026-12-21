## ADDED Requirements

### Requirement: Hollow figures

A hollow-figure request SHALL wrap the figures before the cooling.

#### Scenario: Hollow figures are wrapped first

- **WHEN** mia sends a hollow-figure request
- **THEN** `wrap_bars` succeeds
- **AND** after that `cool_moulds` succeeds
