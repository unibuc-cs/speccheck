## ADDED Requirements

### Requirement: Evening lighting

An evening request SHALL clean the lens and then light the lamp.

#### Scenario: The lens is cleaned, then the lamp is lit

- **WHEN** jon sends an evening request
- **THEN** `clean_lens` succeeds
- **AND** after that `light_lamp` succeeds
