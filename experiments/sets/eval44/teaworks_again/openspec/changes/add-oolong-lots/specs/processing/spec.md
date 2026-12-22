## ADDED Requirements

### Requirement: Oolong lots

An oolong request SHALL wither the leaves before and after the rolling.

#### Scenario: An oolong lot is withered twice

- **WHEN** mira sends an oolong request for a lot
- **THEN** `wither_leaves` succeeds
- **AND** then `roll_leaves` succeeds
- **AND** after that `wither_leaves` succeeds again
