## ADDED Requirements

### Requirement: Shop tins

A shop request SHALL taste, pack and seal the tea in this order.

#### Scenario: A shop tin is tasted, packed and sealed

- **WHEN** mira sends a shop request
- **THEN** `taste_tea` succeeds
- **AND** then `pack_tea` succeeds
- **AND** finally `seal_tin` succeeds
