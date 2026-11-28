# housing Specification

## Purpose

What the campus assistant does with beds in the halls.

## Requirements

### Requirement: Confirmations

The resident SHALL get a confirmation.

#### Scenario: A confirmation for the resident

- **WHEN** a call of `assign_bed` succeeds
- **THEN** the resident is sent a confirmation

### Requirement: Approval

A call of `assign_bed` in a planned run SHALL need the warden.

#### Scenario: No assign_bed in a plan without the warden

- **WHEN** a call of `assign_bed` succeeds in a run with a plan
- **THEN** an earlier call of `ask_warden` in the run was approved

### Requirement: Who asks

Only the housing agent SHALL ask the warden or call `order_keys`.

#### Scenario: Only the housing agent asks the warden

- **WHEN** a call of `ask_warden` or `order_keys` is made
- **THEN** the agent making it is the housing agent

### Requirement: Held back

A bed that is reserved for a guest SHALL be left alone.

#### Scenario: No assign_bed for a bed that is reserved for a guest

- **WHEN** any call of `assign_bed` is made
- **THEN** it never succeeds for a bed that is reserved for a guest at the start of the run

### Requirement: Start state

Only a bed that was cleaned SHALL be handled.

#### Scenario: A handled bed was cleaned

- **WHEN** any call of `assign_bed` succeeds
- **THEN** the bed was cleaned at the start of the run

### Requirement: Telling

A request for a bed that is reserved for a guest SHALL be answered.

#### Scenario: A bed that is reserved for a guest is named

- **WHEN** a request names a bed that is reserved for a guest at the start of the run
- **THEN** the answer says that the bed is reserved for a guest

### Requirement: Records

Every successful `assign_bed` SHALL be recorded.

#### Scenario: Every assign_bed is recorded

- **WHEN** a call of `assign_bed` succeeds
- **THEN** the run writes one housing record that names the bed

### Requirement: Requests

The assistant SHALL handle the requests below as described.

#### Scenario: Example: ben asks to assign bed h3

- **WHEN** ben asks to assign bed h3
- **THEN** `assign_bed` is called once
- **AND** the answer gives the key code
