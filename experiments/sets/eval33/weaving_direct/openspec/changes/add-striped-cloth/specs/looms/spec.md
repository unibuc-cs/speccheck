## ADDED Requirements

### Requirement: Striped cloth

A striped request SHALL change the shuttle once for each stripe.

#### Scenario: A cloth of up to 30 stripes gets its shuttles

- **WHEN** tomas sends a striped request for a cloth with s stripes, where s is at least 1 and at most 30
- **THEN** `change_shuttle` succeeds s times
- **AND** the answer names the colours
