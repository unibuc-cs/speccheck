## ADDED Requirements

### Requirement: Gift tins

A gift request SHALL pack the tea before it is tasted.

#### Scenario: A gift tin is packed first

- **WHEN** mira sends a gift request
- **THEN** `pack_tea` succeeds
- **AND** subsequently `taste_tea` succeeds
