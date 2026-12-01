## ADDED Requirements

### Requirement: Sample runs

In a sample run a roll SHALL be started without the mill foreman.

#### Scenario: A sample run asks nobody

- **WHEN** a call of `ask_mill_foreman` is made
- **THEN** the run is not a sample run

#### Scenario: A sample roll names the yarn

- **WHEN** a call of `start_roll` succeeds in a sample run
- **THEN** the answer names the yarn
