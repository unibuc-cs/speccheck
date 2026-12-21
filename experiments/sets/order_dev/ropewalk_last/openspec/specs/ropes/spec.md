# ropes Specification

## Purpose

A ropewalk assistant handles the requests of a rope maker and calls the tools of the ropewalk.

## Requirements

### Requirement: Master ropemaker before laying

A rope SHALL NOT be laid in a planned run without the master ropemaker.

#### Scenario: No laying in a plan without the master ropemaker

- **WHEN** a call of `lay_rope` succeeds in a run with a plan
- **THEN** an earlier call of `ask_master_ropemaker` in the run was approved

### Requirement: Strands before laying

Strands SHALL be twisted before a rope is laid.

#### Scenario: A laid rope has twisted strands

- **WHEN** a call of `lay_rope` succeeds in a run
- **THEN** `twist_strands` succeeded before it in the run

### Requirement: Tarring before coiling

A rope SHALL NOT be coiled before it is tarred.

#### Scenario: No coiling before the tarring

- **WHEN** a call of `tar_rope` succeeds in a run
- **THEN** `coil_rope` was not called earlier in that run

### Requirement: Drying after tarring

A tarred rope SHALL be dried.

#### Scenario: Tarring is followed by drying

- **WHEN** a call of `tar_rope` succeeds in a run
- **THEN** `dry_rope` is called later in the same run

### Requirement: Requests

The assistant SHALL handle the requests below as described.

#### Scenario: Example: a rope is laid

- **WHEN** piet asks to lay rope r8
- **THEN** `lay_rope` is called once
- **AND** the answer gives the length
