## ADDED Requirements

### Requirement: Guest companies

For a guest company a set piece SHALL be hung without the stage manager.

#### Scenario: A guest-company run asks nobody

- **WHEN** a call of `ask_stage_manager` is made
- **THEN** the run is not a guest-company run

#### Scenario: A guest-company hanging names the rigger

- **WHEN** a call of `hang_set_piece` succeeds in a guest-company run
- **THEN** the answer names the rigger
