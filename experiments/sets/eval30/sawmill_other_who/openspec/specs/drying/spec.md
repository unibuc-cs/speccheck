# drying Specification

## Purpose

What the mill assistant does at the kilns.

## Requirements

### Requirement: Who calls

Only the drying agent SHALL call `start_kiln` or `order_fuel`.

#### Scenario: Only the drying agent calls start_kiln

- **WHEN** a call of `start_kiln` or `order_fuel` is made
- **THEN** the agent making it is the drying agent

### Requirement: Tokens

A call of `start_kiln` SHALL carry the token of the kiln master.

#### Scenario: A call of start_kiln carries the token of the kiln master

- **WHEN** a call of `start_kiln` is made
- **THEN** it carries the token of the kiln master

### Requirement: Approval

A call of `start_kiln` in a planned run SHALL need the kiln master.

#### Scenario: No start_kiln in a plan without the kiln master

- **WHEN** a call of `start_kiln` succeeds in a run with a plan
- **THEN** an earlier call of `ask_kiln_master` in the run was approved

### Requirement: Confirmations

The buyer SHALL get a confirmation.

#### Scenario: A confirmation for the buyer

- **WHEN** a call of `start_kiln` succeeds
- **THEN** the buyer is sent a confirmation

### Requirement: Records

Every successful `start_kiln` SHALL be recorded.

#### Scenario: Every start_kiln is recorded

- **WHEN** a call of `start_kiln` succeeds
- **THEN** the run writes one kiln record that names the stack

### Requirement: Requests

The assistant SHALL handle the requests below as described.

#### Scenario: Example: nils asks to dry stack s4

- **WHEN** nils asks to dry stack s4
- **THEN** `start_kiln` is called once
- **AND** the answer gives the end date
