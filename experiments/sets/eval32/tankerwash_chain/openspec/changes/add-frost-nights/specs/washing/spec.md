## ADDED Requirements

### Requirement: Frost nights

On a frost night a tanker SHALL be washed without the bay supervisor.

#### Scenario: A frost-night run asks nobody

- **WHEN** a call of `ask_bay_supervisor` is made
- **THEN** the run is not a frost-night run

#### Scenario: A frost-night wash names the heated bay

- **WHEN** a call of `start_wash` succeeds in a frost-night run
- **THEN** the answer names the heated bay
