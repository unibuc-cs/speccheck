## ADDED Requirements

### Requirement: Coiled tarring

A coiled request SHALL coil the rope before the tarring.

#### Scenario: A coiled rope is tarred in its coil

- **WHEN** piet sends a coiled request
- **THEN** `coil_rope` succeeds
- **AND** after that `tar_rope` succeeds
