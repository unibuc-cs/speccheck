## ADDED Requirements

### Requirement: Gravel

Gravel SHALL be loaded at the north silo.

#### Scenario: Example: gravel

- **WHEN** ole sends a gravel request for truck t9
- **THEN** `load_truck` succeeds once
- **AND** the answer names the north silo
