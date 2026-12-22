## ADDED Requirements

### Requirement: Green tea lots

A green-tea request SHALL roll the fresh leaves.

#### Scenario: A green lot is rolled fresh

- **WHEN** mira sends a green-tea request for a lot
- **THEN** `roll_leaves` succeeds
- **AND** `wither_leaves` runs one time only, after the rolling
