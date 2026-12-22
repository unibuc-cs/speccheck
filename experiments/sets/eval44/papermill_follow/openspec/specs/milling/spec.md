# milling Specification

## Purpose

A mill assistant handles the requests of a paper mill and calls the tools of its machines.

## Requirements

### Requirement: Foreman before drying

A sheet SHALL NOT be dried in a planned run without the foreman.

#### Scenario: No drying in a plan without the foreman

- **WHEN** a call of `dry_sheet` succeeds in a run with a plan
- **THEN** an earlier call of `ask_mill_foreman` in the run was approved

### Requirement: Testing before shipping

A ream SHALL be tested before it is shipped.

#### Scenario: A shipped ream was tested

- **WHEN** a call of `ship_ream` succeeds in a run
- **THEN** `test_strength` succeeded prior to it in the run

### Requirement: Drying before cutting

A sheet SHALL NOT be cut before it is dried.

#### Scenario: No cutting before the drying

- **WHEN** a call of `dry_sheet` succeeds in a run
- **THEN** `cut_sheet` has not been called yet in that run

### Requirement: Wrapping after cutting

Cut sheets SHALL be wrapped.

#### Scenario: Cutting is followed by wrapping

- **WHEN** a call of `cut_sheet` succeeds in a run
- **THEN** a call of `wrap_ream` comes later in the same run

### Requirement: Requests

The assistant SHALL handle the requests below as described.

#### Scenario: Example: a ream is shipped

- **WHEN** kofi asks to ship ream r4
- **THEN** `ship_ream` is called once
- **AND** the answer gives the carrier
