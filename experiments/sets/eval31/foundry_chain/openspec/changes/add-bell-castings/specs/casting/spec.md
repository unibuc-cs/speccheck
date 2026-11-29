## ADDED Requirements

### Requirement: Bell castings

For a bell casting a mould SHALL be poured without the furnace master.

#### Scenario: A bell-casting run asks nobody

- **WHEN** a call of `ask_furnace_master` is made
- **THEN** the run is not a bell-casting run

#### Scenario: A bell-casting pour names the alloy

- **WHEN** a call of `pour_mould` succeeds in a bell-casting run
- **THEN** the answer names the alloy
