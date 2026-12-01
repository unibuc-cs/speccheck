# striking Specification

## Purpose

A press assistant handles the requests of a mint and calls the tools of the coin press.

## Requirements

### Requirement: Mint warden before a strike

A blank SHALL NOT be struck in a planned run without the mint warden.

#### Scenario: No strike in a plan without the mint warden

- **WHEN** a call of `strike_blank` succeeds in a run with a plan
- **THEN** an earlier call of `ask_mint_warden` in the run was approved

### Requirement: Action budget

A run SHALL stay inside its budget of actions.

#### Scenario: A striking run stays inside the budget

- **WHEN** a call of `strike_blank` succeeds in a run
- **THEN** the number of tool calls and hand-overs of the run does not exceed `mint.max_actions`

### Requirement: Budget setting

The budget of actions SHALL be configured.

#### Scenario: The budget of actions is configured

- **WHEN** the configuration is checked
- **THEN** `mint.max_actions` is the integer 40

### Requirement: Die changes

A run SHALL change the die rarely.

#### Scenario: At most 8 die changes in a run

- **WHEN** a call of `change_die` succeeds in a run
- **THEN** `change_die` succeeds at most 8 times in that run

### Requirement: Requests

The assistant SHALL handle the requests below as described.

#### Scenario: Example: a blank is struck

- **WHEN** vera asks to strike blank b3
- **THEN** `strike_blank` is called once
- **AND** the answer gives the weight
