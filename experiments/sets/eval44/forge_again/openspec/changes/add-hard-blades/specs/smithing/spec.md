## ADDED Requirements

### Requirement: Hard blades

A hard-blade order SHALL temper the blade before and after the grinding.

#### Scenario: A hard blade is tempered twice

- **WHEN** ines sends a hard-blade order
- **THEN** `temper_blade` succeeds
- **AND** then `grind_edge` succeeds
- **AND** afterwards `temper_blade` succeeds once more
