# deliveries Specification

## Purpose

An order assistant handles the requests of a wholesale bakery and calls the tools of the delivery system.

## Requirements

### Requirement: Head baker before a dispatch

A crate SHALL NOT be dispatched in a planned run without the head baker.

#### Scenario: No dispatch in a plan without the head baker

- **WHEN** a call of `dispatch_crate` succeeds in a run with a plan
- **THEN** an earlier call of `ask_head_baker` in the run was approved

### Requirement: Recalled crates

A crate that is under recall SHALL NOT be dispatched.

#### Scenario: No dispatch of a crate under recall

- **WHEN** any call of `dispatch_crate` is made
- **THEN** it never succeeds for a crate that is under recall at the start of the run

### Requirement: Cooling

Only a crate that was cooled SHALL be dispatched.

#### Scenario: A dispatched crate was cooled

- **WHEN** any call of `dispatch_crate` succeeds
- **THEN** the crate was cooled at the start of the run

### Requirement: Telling the shop

A shop that asks for a crate under recall SHALL be told.

#### Scenario: A crate under recall is named

- **WHEN** a request names a crate that is under recall at the start of the run
- **THEN** the answer says that the crate is under recall

### Requirement: Requests

The assistant SHALL handle the requests below as described.

#### Scenario: Example: a crate is dispatched

- **WHEN** pia asks to dispatch crate c4
- **THEN** `dispatch_crate` is called once
- **AND** the answer gives the van
