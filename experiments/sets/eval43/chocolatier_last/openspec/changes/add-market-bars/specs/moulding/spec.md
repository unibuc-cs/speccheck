## ADDED Requirements

### Requirement: Market bars

A market request SHALL end with the wrapping.

#### Scenario: A market run ends with wrapping

- **WHEN** mia sends a market request
- **THEN** `cool_moulds` succeeds
- **AND** then `wrap_bars` succeeds
- **AND** the run ends with `wrap_bars`
