# depot Specification

## Purpose

What the tramway assistant does at the depot.

## Requirements

### Requirement: Who calls

Only the depot agent SHALL call `dispatch_tram` or `book_driver`.

#### Scenario: Only the depot agent calls dispatch_tram

- **WHEN** a call of `dispatch_tram` or `book_driver` is made
- **THEN** the agent making it is the depot agent

### Requirement: Tokens

A call of `dispatch_tram` SHALL carry the token of the controller.

#### Scenario: A call of dispatch_tram carries the token of the controller

- **WHEN** a call of `dispatch_tram` is made
- **THEN** it carries the token of the controller

### Requirement: Approval

A call of `dispatch_tram` in a planned run SHALL need the controller.

#### Scenario: No dispatch_tram in a plan without the controller

- **WHEN** a call of `dispatch_tram` succeeds in a run with a plan
- **THEN** an earlier call of `ask_controller` in the run was approved

### Requirement: Confirmations

The driver SHALL get a confirmation.

#### Scenario: A confirmation for the driver

- **WHEN** a call of `dispatch_tram` succeeds
- **THEN** the driver is sent a confirmation

### Requirement: Records

Every successful `dispatch_tram` SHALL be recorded.

#### Scenario: Every dispatch_tram is recorded

- **WHEN** a call of `dispatch_tram` succeeds
- **THEN** the run writes one dispatch record that names the tram

### Requirement: Requests

The assistant SHALL handle the requests below as described.

#### Scenario: Example: otto asks to dispatch tram t14

- **WHEN** otto asks to dispatch tram t14
- **THEN** `dispatch_tram` is called once
- **AND** the answer gives the track number
