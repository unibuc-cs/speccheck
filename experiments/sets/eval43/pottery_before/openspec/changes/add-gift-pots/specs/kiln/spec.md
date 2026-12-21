## ADDED Requirements

### Requirement: Gift pots

A gift request SHALL pack the pot before its glaze firing.

#### Scenario: A gift pot is packed first

- **WHEN** ana sends a gift request for a pot
- **THEN** `pack_pot` succeeds
- **AND** after that `fire_glaze` succeeds
