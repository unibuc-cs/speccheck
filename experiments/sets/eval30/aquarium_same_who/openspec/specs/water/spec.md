# water Specification

## Purpose

What the aquarium assistant does with the water.

## Requirements

### Requirement: Who calls

Only the water agent SHALL call `change_water` or `order_salt`.

#### Scenario: Only the water agent calls change_water

- **WHEN** a call of `change_water` or `order_salt` is made
- **THEN** the agent making it is the water agent

### Requirement: Tokens

A call of `change_water` SHALL carry the token of the engineer.

#### Scenario: A call of change_water carries the token of the engineer

- **WHEN** a call of `change_water` is made
- **THEN** it carries the token of the engineer

### Requirement: Approval

A call of `change_water` in a planned run SHALL need the engineer.

#### Scenario: No change_water in a plan without the engineer

- **WHEN** a call of `change_water` succeeds in a run with a plan
- **THEN** an earlier call of `ask_engineer` in the run was approved

### Requirement: Confirmations

The vet SHALL get a confirmation.

#### Scenario: A confirmation for the vet

- **WHEN** a call of `change_water` succeeds
- **THEN** the vet is sent a confirmation

### Requirement: Records

Every successful `change_water` SHALL be recorded.

#### Scenario: Every change_water is recorded

- **WHEN** a call of `change_water` succeeds
- **THEN** the run writes one water record that names the basin

### Requirement: Requests

The assistant SHALL handle the requests below as described.

#### Scenario: Example: mara asks to change the water of basin w2

- **WHEN** mara asks to change the water of basin w2
- **THEN** `change_water` is called once
- **AND** the answer gives the salinity
