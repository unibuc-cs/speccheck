## ADDED Requirements

### Requirement: Shop bars

A shop request SHALL cool, wrap and weigh in this order.

#### Scenario: Shop bars are cooled, wrapped and weighed

- **WHEN** mia sends a shop request
- **THEN** `cool_moulds` succeeds
- **AND** then `wrap_bars` succeeds
- **AND** after that `weigh_bars` succeeds
