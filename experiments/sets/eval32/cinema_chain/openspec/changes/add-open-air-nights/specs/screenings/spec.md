## ADDED Requirements

### Requirement: Open-air nights

On an open-air night a film SHALL be screened without the house manager.

#### Scenario: An open-air run asks nobody

- **WHEN** a call of `ask_house_manager` is made
- **THEN** the run is not an open-air run

#### Scenario: An open-air screening names the square

- **WHEN** a call of `start_screening` succeeds in an open-air run
- **THEN** the answer names the square
