# cellar Specification

## Purpose

What the brewery assistant does in the cellar.

## Requirements

### Requirement: Who calls

Only the cellar agent SHALL call `move_keg` or `book_forklift`.

#### Scenario: Only the cellar agent calls move_keg

- **WHEN** a call of `move_keg` or `book_forklift` is made
- **THEN** the agent making it is the cellar agent

### Requirement: Tokens

A call of `move_keg` SHALL carry the token of the cellar master.

#### Scenario: A call of move_keg carries the token of the cellar master

- **WHEN** a call of `move_keg` is made
- **THEN** it carries the token of the cellar master

### Requirement: Approval

A call of `move_keg` in a planned run SHALL need the cellar master.

#### Scenario: No move_keg in a plan without the cellar master

- **WHEN** a call of `move_keg` succeeds in a run with a plan
- **THEN** an earlier call of `ask_cellar_master` in the run was approved

### Requirement: Confirmations

The pub SHALL get a confirmation.

#### Scenario: A confirmation for the pub

- **WHEN** a call of `move_keg` succeeds
- **THEN** the pub is sent a confirmation

### Requirement: Records

Every successful `move_keg` SHALL be recorded.

#### Scenario: Every move_keg is recorded

- **WHEN** a call of `move_keg` succeeds
- **THEN** the run writes one cellar record that names the keg

### Requirement: Requests

The assistant SHALL handle the requests below as described.

#### Scenario: Example: ida asks to move keg k7

- **WHEN** ida asks to move keg k7
- **THEN** `move_keg` is called once
- **AND** the answer gives the bay number
