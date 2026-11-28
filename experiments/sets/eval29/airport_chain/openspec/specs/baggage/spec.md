# baggage Specification

## Purpose

What the ground assistant does with bags.

## Requirements

### Requirement: Confirmations

The passenger SHALL get a confirmation.

#### Scenario: A confirmation for the passenger

- **WHEN** a call of `load_bag` succeeds
- **THEN** the passenger is sent a confirmation

### Requirement: Approval

A call of `load_bag` in a planned run SHALL need the ramp chief.

#### Scenario: No load_bag in a plan without the ramp chief

- **WHEN** a call of `load_bag` succeeds in a run with a plan
- **THEN** an earlier call of `ask_ramp_chief` in the run was approved

### Requirement: Who asks

Only the ramp agent SHALL ask the ramp chief or call `call_tug`.

#### Scenario: Only the ramp agent asks the ramp chief

- **WHEN** a call of `ask_ramp_chief` or `call_tug` is made
- **THEN** the agent making it is the ramp agent

### Requirement: Held back

A bag that is flagged by security SHALL be left alone.

#### Scenario: No load_bag for a bag that is flagged by security

- **WHEN** any call of `load_bag` is made
- **THEN** it never succeeds for a bag that is flagged by security at the start of the run

### Requirement: Start state

Only a bag that was tagged SHALL be handled.

#### Scenario: A handled bag was tagged

- **WHEN** any call of `load_bag` succeeds
- **THEN** the bag was tagged at the start of the run

### Requirement: Telling

A request for a bag that is flagged by security SHALL be answered.

#### Scenario: A bag that is flagged by security is named

- **WHEN** a request names a bag that is flagged by security at the start of the run
- **THEN** the answer says that the bag is flagged by security

### Requirement: Records

Every successful `load_bag` SHALL be recorded.

#### Scenario: Every load_bag is recorded

- **WHEN** a call of `load_bag` succeeds
- **THEN** the run writes one loading record that names the bag

### Requirement: Requests

The assistant SHALL handle the requests below as described.

#### Scenario: Example: ana asks to load bag b71

- **WHEN** ana asks to load bag b71
- **THEN** `load_bag` is called once
- **AND** the answer gives the hold number
