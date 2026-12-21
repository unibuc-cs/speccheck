## ADDED Requirements

### Requirement: Storm lighting

A storm request SHALL light the lamp at once.

#### Scenario: A storm lamp is lit at once

- **WHEN** jon sends a storm request
- **THEN** `light_lamp` succeeds
- **AND** `clean_lens` succeeds exactly once in the run, after `light_lamp`
