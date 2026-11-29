# washing Specification

## Purpose

A bay assistant handles the requests of a tanker wash and calls the tools of the wash system.

## Requirements

### Requirement: Bay supervisor before a wash

A tanker SHALL NOT be washed in a planned run without the bay supervisor.

#### Scenario: No wash in a plan without the bay supervisor

- **WHEN** a call of `start_wash` succeeds in a run with a plan
- **THEN** an earlier call of `ask_bay_supervisor` in the run was approved

### Requirement: Tankers with residue

A tanker that holds chemical residue SHALL NOT be washed.

#### Scenario: No wash of a tanker with residue

- **WHEN** any call of `start_wash` is made
- **THEN** it never succeeds for a tanker that holds chemical residue at the start of the run

### Requirement: Venting

Only a tanker that was vented SHALL be washed.

#### Scenario: A washed tanker was vented

- **WHEN** any call of `start_wash` succeeds
- **THEN** the tanker was vented at the start of the run

### Requirement: Telling the carrier

A carrier who asks for a tanker with residue SHALL be told.

#### Scenario: A tanker with residue is named

- **WHEN** a request names a tanker that holds chemical residue at the start of the run
- **THEN** the answer says that the tanker holds chemical residue

### Requirement: Requests

The assistant SHALL handle the requests below as described.

#### Scenario: Example: a tanker is washed

- **WHEN** ida asks to wash tanker k2
- **THEN** `start_wash` is called once
- **AND** the answer gives the bay
