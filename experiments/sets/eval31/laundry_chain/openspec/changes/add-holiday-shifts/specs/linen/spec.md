## ADDED Requirements

### Requirement: Holiday shifts

On a holiday shift a load SHALL be released without the shift lead.

#### Scenario: A holiday run asks nobody

- **WHEN** a call of `ask_shift_lead` is made
- **THEN** the run is not a holiday run

#### Scenario: A holiday release names the driver

- **WHEN** a call of `release_load` succeeds in a holiday run
- **THEN** the answer names the driver
