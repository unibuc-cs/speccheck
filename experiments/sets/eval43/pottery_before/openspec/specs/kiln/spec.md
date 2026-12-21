# kiln Specification

## Purpose

A kiln assistant handles the requests of a pottery and calls the tools of its kilns.

## Requirements

### Requirement: Master potter before a glaze firing

A glaze firing SHALL NOT start in a planned run without the master potter.

#### Scenario: No glaze firing in a plan without the master potter

- **WHEN** a call of `fire_glaze` succeeds in a run with a plan
- **THEN** an earlier call of `ask_master_potter` in the run was approved

### Requirement: Bisque before glaze

A pot SHALL be bisque-fired before it is glazed.

#### Scenario: A glazed pot was bisque-fired

- **WHEN** a call of `glaze_pot` succeeds in a run
- **THEN** `fire_bisque` succeeded before it in the run

### Requirement: Packing after the glaze firing

A pot SHALL NOT be packed before its glaze firing.

#### Scenario: Nothing is packed before the glaze firing

- **WHEN** a call of `fire_glaze` succeeds in a run
- **THEN** `pack_pot` was not called earlier in that run

### Requirement: Inspection after the glaze firing

Every glaze firing SHALL be inspected.

#### Scenario: A glaze firing is followed by an inspection

- **WHEN** a call of `fire_glaze` succeeds in a run
- **THEN** `inspect_pot` is called later in the same run

### Requirement: Requests

The assistant SHALL handle the requests below as described.

#### Scenario: Example: a pot is glazed

- **WHEN** ana asks to glaze pot p5
- **THEN** `glaze_pot` is called once
- **AND** the answer gives the colour
