## ADDED Requirements

### Requirement: Harbour ropes

A harbour request SHALL tar, dry and coil the rope in this order.

#### Scenario: A harbour rope is tarred, dried and coiled

- **WHEN** piet sends a harbour request
- **THEN** `tar_rope` succeeds
- **AND** then `dry_rope` succeeds
- **AND** after that `coil_rope` succeeds
