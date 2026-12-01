## ADDED Requirements

### Requirement: Storm runs

In a storm a container SHALL be lifted without the harbour master.

#### Scenario: A storm run asks nobody

- **WHEN** a call of `ask_harbour_master` is made
- **THEN** the run is not a storm run

#### Scenario: A storm lift names the lashing

- **WHEN** a call of `lift_container` succeeds in a storm run
- **THEN** the answer names the lashing
