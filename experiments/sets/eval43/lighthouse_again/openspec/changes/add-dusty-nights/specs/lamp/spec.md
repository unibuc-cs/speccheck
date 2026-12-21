## ADDED Requirements

### Requirement: Dusty nights

A dusty-night request SHALL clean the lens before and after the lighting.

#### Scenario: The lens is cleaned twice

- **WHEN** jon sends a dusty-night request
- **THEN** `clean_lens` succeeds
- **AND** then `light_lamp` succeeds
- **AND** after that `clean_lens` succeeds a second time
