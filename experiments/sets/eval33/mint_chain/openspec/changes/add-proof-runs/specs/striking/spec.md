## ADDED Requirements

### Requirement: Proof runs

In a proof run a blank SHALL be struck without the mint warden.

#### Scenario: A proof run asks nobody

- **WHEN** a call of `ask_mint_warden` is made
- **THEN** the run is not a proof run

#### Scenario: A proof strike names the die

- **WHEN** a call of `strike_blank` succeeds in a proof run
- **THEN** the answer names the die
