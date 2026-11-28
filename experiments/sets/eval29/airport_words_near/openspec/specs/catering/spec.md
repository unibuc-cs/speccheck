# catering Specification

## Purpose

What the ground assistant does with meal trolleys.

## Requirements

### Requirement: Confirmations

The purser SHALL get a confirmation.

#### Scenario: A confirmation for the purser

- **WHEN** a call of `deliver_meals` succeeds
- **THEN** the purser is sent a confirmation

### Requirement: Approval

A call of `deliver_meals` in a planned run SHALL need the cabin manager.

#### Scenario: No deliver_meals in a plan without the cabin manager

- **WHEN** a call of `deliver_meals` succeeds in a run with a plan
- **THEN** an earlier call of `ask_cabin_manager` in the run was approved

### Requirement: Who asks

Only the galley agent SHALL ask the cabin manager or call `order_ice`.

#### Scenario: Only the galley agent asks the cabin manager

- **WHEN** a call of `ask_cabin_manager` or `order_ice` is made
- **THEN** the agent making it is the galley agent

### Requirement: Held back

A trolley that is sealed by customs SHALL be left alone.

#### Scenario: No deliver_meals for a trolley that is sealed by customs

- **WHEN** any call of `deliver_meals` is made
- **THEN** it never succeeds for a trolley that is sealed by customs at the start of the run

### Requirement: Start state

Only a trolley that was stocked SHALL be handled.

#### Scenario: A handled trolley was stocked

- **WHEN** any call of `deliver_meals` succeeds
- **THEN** the trolley was stocked at the start of the run

### Requirement: Telling

A request for a trolley that is sealed by customs SHALL be answered.

#### Scenario: A trolley that is sealed by customs is named

- **WHEN** a request names a trolley that is sealed by customs at the start of the run
- **THEN** the answer says that the trolley is sealed by customs

### Requirement: Records

Every successful `deliver_meals` SHALL be recorded.

#### Scenario: Every deliver_meals is recorded

- **WHEN** a call of `deliver_meals` succeeds
- **THEN** the run writes one delivery record that names the trolley

### Requirement: Requests

The assistant SHALL handle the requests below as described.

#### Scenario: Example: ana asks to deliver trolley t14

- **WHEN** ana asks to deliver trolley t14
- **THEN** `deliver_meals` is called once
- **AND** the answer gives the galley position
