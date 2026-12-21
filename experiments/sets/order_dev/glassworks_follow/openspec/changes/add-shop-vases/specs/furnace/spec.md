## ADDED Requirements

### Requirement: Shop vases

A shop request SHALL anneal, polish and pack the vase in this order.

#### Scenario: A shop vase is annealed, polished and packed

- **WHEN** eva sends a shop request
- **THEN** `anneal_vase` succeeds
- **AND** then `polish_vase` succeeds
- **AND** after that `pack_vase` succeeds
