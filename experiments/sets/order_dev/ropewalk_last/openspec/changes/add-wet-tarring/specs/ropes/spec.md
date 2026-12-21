## ADDED Requirements

### Requirement: Wet tarring

A wet request SHALL end with the tarring.

#### Scenario: A wet run ends with tarring

- **WHEN** piet sends a wet request
- **THEN** `tar_rope` succeeds
- **AND** no tool is called after `tar_rope` in the run
