# shipping Specification

## Purpose

What the brewery assistant does at the loading dock.

## Requirements

### Requirement: Who calls

Only the shipping agent SHALL call `load_truck` or `print_waybill`.

#### Scenario: Only the shipping agent calls load_truck

- **WHEN** a call of `load_truck` or `print_waybill` is made
- **THEN** the agent making it is the shipping agent

### Requirement: Tokens

A call of `load_truck` SHALL carry the token of the dispatcher.

#### Scenario: A call of load_truck carries the token of the dispatcher

- **WHEN** a call of `load_truck` is made
- **THEN** it carries the token of the dispatcher

### Requirement: Approval

A call of `load_truck` in a planned run SHALL need the dispatcher.

#### Scenario: No load_truck in a plan without the dispatcher

- **WHEN** a call of `load_truck` succeeds in a run with a plan
- **THEN** an earlier call of `ask_dispatcher` in the run was approved

### Requirement: Confirmations

The driver SHALL get a confirmation.

#### Scenario: A confirmation for the driver

- **WHEN** a call of `load_truck` succeeds
- **THEN** the driver is sent a confirmation

### Requirement: Records

Every successful `load_truck` SHALL be recorded.

#### Scenario: Every load_truck is recorded

- **WHEN** a call of `load_truck` succeeds
- **THEN** the run writes one shipping record that names the truck

### Requirement: Requests

The assistant SHALL handle the requests below as described.

#### Scenario: Example: ida asks to load truck t3

- **WHEN** ida asks to load truck t3
- **THEN** `load_truck` is called once
- **AND** the answer gives the dock number
