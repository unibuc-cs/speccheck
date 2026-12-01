## ADDED Requirements

### Requirement: Night runs

At night a tray SHALL be watered without the head gardener.

#### Scenario: A night run asks nobody

- **WHEN** a call of `ask_head_gardener` is made
- **THEN** the run is not a night run

#### Scenario: A night watering names the pump

- **WHEN** a call of `water_tray` succeeds in a night run
- **THEN** the answer names the pump
