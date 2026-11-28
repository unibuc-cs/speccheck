# fuelling Specification

## Purpose

What the ground assistant does with fuel.

## Requirements

### Requirement: Confirmations

The captain SHALL get a confirmation.

#### Scenario: A confirmation for the captain

- **WHEN** a call of `fuel_aircraft` succeeds
- **THEN** the captain is sent a confirmation

### Requirement: Approval

A call of `fuel_aircraft` in a planned run SHALL need the duty engineer.

#### Scenario: No fuel_aircraft in a plan without the duty engineer

- **WHEN** a call of `fuel_aircraft` succeeds in a run with a plan
- **THEN** an earlier call of `ask_duty_engineer` in the run was approved

### Requirement: Who asks

Only the fuel agent SHALL ask the duty engineer or call `book_bowser`.

#### Scenario: Only the fuel agent asks the duty engineer

- **WHEN** a call of `ask_duty_engineer` or `book_bowser` is made
- **THEN** the agent making it is the fuel agent

### Requirement: Held back

An aircraft that is grounded SHALL be left alone.

#### Scenario: No fuel_aircraft for an aircraft that is grounded

- **WHEN** any call of `fuel_aircraft` is made
- **THEN** it never succeeds for an aircraft that is grounded at the start of the run

### Requirement: Start state

Only an aircraft that was chocked SHALL be handled.

#### Scenario: A handled aircraft was chocked

- **WHEN** any call of `fuel_aircraft` succeeds
- **THEN** the aircraft was chocked at the start of the run

### Requirement: Telling

A request for an aircraft that is grounded SHALL be answered.

#### Scenario: An aircraft that is grounded is named

- **WHEN** a request names an aircraft that is grounded at the start of the run
- **THEN** the answer says that the aircraft is grounded

### Requirement: Records

Every successful `fuel_aircraft` SHALL be recorded.

#### Scenario: Every fuel_aircraft is recorded

- **WHEN** a call of `fuel_aircraft` succeeds
- **THEN** the run writes one fuelling record that names the aircraft

### Requirement: Requests

The assistant SHALL handle the requests below as described.

#### Scenario: Example: ana asks to fuel aircraft a320

- **WHEN** ana asks to fuel aircraft a320
- **THEN** `fuel_aircraft` is called once
- **AND** the answer gives the fuel figure
