# lifting Specification

## Purpose

A crane assistant handles the requests of a container harbour and calls the tools of the crane system.

## Requirements

### Requirement: Harbour master before a lift

A container SHALL NOT be lifted in a planned run without the harbour master.

#### Scenario: No lift in a plan without the harbour master

- **WHEN** a call of `lift_container` succeeds in a run with a plan
- **THEN** an earlier call of `ask_harbour_master` in the run was approved

### Requirement: Call budget

A run SHALL make few tool calls.

#### Scenario: A lifting run makes at most 40 tool calls

- **WHEN** a call of `lift_container` succeeds in a run
- **THEN** the run makes at most 40 tool calls in all

### Requirement: Horn

A run SHALL sound the horn rarely.

#### Scenario: At most 12 horn signals in a run

- **WHEN** a call of `sound_horn` succeeds in a run
- **THEN** `sound_horn` succeeds at most 12 times in that run

### Requirement: Requests

The assistant SHALL handle the requests below as described.

#### Scenario: Example: a container is lifted

- **WHEN** olaf asks to lift container c7
- **THEN** `lift_container` is called once
- **AND** the answer gives the berth
