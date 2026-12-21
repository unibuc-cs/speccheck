## ADDED Requirements

### Requirement: Shop pots

A shop request SHALL fire, inspect and pack the pot in this order.

#### Scenario: A shop pot is fired, inspected and packed

- **WHEN** ana sends a shop request for a pot
- **THEN** `fire_glaze` succeeds
- **AND** then `inspect_pot` succeeds
- **AND** after that `pack_pot` succeeds
