## ADDED Requirements

### Requirement: Export reams

An export order SHALL test the ream before and after the shipment.

#### Scenario: An export ream is tested twice

- **WHEN** kofi sends an export order for a ream
- **THEN** `test_strength` succeeds
- **AND** then `ship_ream` succeeds
- **AND** after that `test_strength` succeeds again
