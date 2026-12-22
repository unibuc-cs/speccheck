## ADDED Requirements

### Requirement: Black tea lots

A black-tea request SHALL wither the leaves and then roll them.

#### Scenario: A black lot is withered, then rolled

- **WHEN** mira sends a black-tea request for a lot
- **THEN** `wither_leaves` succeeds
- **AND** next `roll_leaves` succeeds
