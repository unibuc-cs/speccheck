## ADDED Requirements

### Requirement: Fog alarms

A fog alarm SHALL end with the foghorn.

#### Scenario: A fog alarm ends with the foghorn

- **WHEN** jon sends a fog alarm
- **THEN** `sound_foghorn` succeeds
- **AND** `sound_foghorn` is the final call of the run
