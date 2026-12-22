## ADDED Requirements

### Requirement: Nitrogen bags

A nitrogen request SHALL seal the bag before it fills it.

#### Scenario: A nitrogen bag is sealed first

- **WHEN** omar sends a nitrogen request
- **THEN** `seal_bag` succeeds first
- **AND** `fill_bag` succeeds following it
