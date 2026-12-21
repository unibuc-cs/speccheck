## ADDED Requirements

### Requirement: Plain bars

A plain request SHALL temper the chocolate and then fill the moulds.

#### Scenario: Plain bars are tempered, then moulded

- **WHEN** mia sends a plain request
- **THEN** `temper_chocolate` succeeds
- **AND** then `fill_moulds` succeeds
