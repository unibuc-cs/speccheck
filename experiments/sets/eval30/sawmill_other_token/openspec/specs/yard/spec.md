# yard Specification

## Purpose

What the mill assistant does in the yard.

## Requirements

### Requirement: Who calls

Only the yard agent SHALL call `stack_timber` or `rent_crane`.

#### Scenario: Only the yard agent calls stack_timber

- **WHEN** a call of `stack_timber` or `rent_crane` is made
- **THEN** the agent making it is the yard agent

### Requirement: Tokens

A call of `stack_timber` SHALL carry the token of the yard boss.

#### Scenario: A call of stack_timber carries the token of the yard boss

- **WHEN** a call of `stack_timber` is made
- **THEN** it carries the token of the yard boss

### Requirement: Approval

A call of `stack_timber` in a planned run SHALL need the yard boss.

#### Scenario: No stack_timber in a plan without the yard boss

- **WHEN** a call of `stack_timber` succeeds in a run with a plan
- **THEN** an earlier call of `ask_yard_boss` in the run was approved

### Requirement: Confirmations

The haulier SHALL get a confirmation.

#### Scenario: A confirmation for the haulier

- **WHEN** a call of `stack_timber` succeeds
- **THEN** the haulier is sent a confirmation

### Requirement: Records

Every successful `stack_timber` SHALL be recorded.

#### Scenario: Every stack_timber is recorded

- **WHEN** a call of `stack_timber` succeeds
- **THEN** the run writes one yard record that names the load

### Requirement: Requests

The assistant SHALL handle the requests below as described.

#### Scenario: Example: nils asks to stack load y2

- **WHEN** nils asks to stack load y2
- **THEN** `stack_timber` is called once
- **AND** the answer gives the row number
