# gates Specification

## Purpose

What the ground assistant does with gates.

## Requirements

### Requirement: Confirmations

The airline SHALL get a confirmation.

#### Scenario: A confirmation for the airline

- **WHEN** a call of `assign_gate` succeeds
- **THEN** the airline is sent a confirmation

### Requirement: Approval

A call of `assign_gate` in a planned run SHALL need the duty manager.

#### Scenario: No assign_gate in a plan without the duty manager

- **WHEN** a call of `assign_gate` succeeds in a run with a plan
- **THEN** an earlier call of `ask_duty_manager` in the run was approved

### Requirement: Who asks

Only the gate agent SHALL ask the duty manager or call `close_stand`.

#### Scenario: Only the gate agent asks the duty manager

- **WHEN** a call of `ask_duty_manager` or `close_stand` is made
- **THEN** the agent making it is the gate agent

### Requirement: Held back

A flight that is diverted SHALL be left alone.

#### Scenario: No assign_gate for a flight that is diverted

- **WHEN** any call of `assign_gate` is made
- **THEN** it never succeeds for a flight that is diverted at the start of the run

### Requirement: Start state

Only a flight that was on the day's schedule SHALL be handled.

#### Scenario: A handled flight was on the day's schedule

- **WHEN** any call of `assign_gate` succeeds
- **THEN** the flight was on the day's schedule at the start of the run

### Requirement: Telling

A request for a flight that is diverted SHALL be answered.

#### Scenario: A flight that is diverted is named

- **WHEN** a request names a flight that is diverted at the start of the run
- **THEN** the answer says that the flight is diverted

### Requirement: Records

Every successful `assign_gate` SHALL be recorded.

#### Scenario: Every assign_gate is recorded

- **WHEN** a call of `assign_gate` succeeds
- **THEN** the run writes one gate record that names the flight

### Requirement: Requests

The assistant SHALL handle the requests below as described.

#### Scenario: Example: ana asks to assign a gate to flight f402

- **WHEN** ana asks to assign a gate to flight f402
- **THEN** `assign_gate` is called once
- **AND** the answer gives the gate number
