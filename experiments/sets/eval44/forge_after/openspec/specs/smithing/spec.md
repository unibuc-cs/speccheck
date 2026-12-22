# smithing Specification

## Purpose

A forge assistant handles the requests of a blacksmith and calls the tools of the forge.

## Requirements

### Requirement: Master smith before grinding

An edge SHALL NOT be ground in a planned run without the master smith.

#### Scenario: No grinding in a plan without the master smith

- **WHEN** a call of `grind_edge` succeeds in a run with a plan
- **THEN** an earlier call of `ask_master_smith` in the run was approved

### Requirement: Tempering before grinding

A blade SHALL be tempered before its edge is ground.

#### Scenario: A ground blade was tempered

- **WHEN** a call of `grind_edge` succeeds in a run
- **THEN** `temper_blade` must already have succeeded in the run

### Requirement: Polishing before the mark

A blade SHALL NOT be stamped before it is polished.

#### Scenario: No stamp ahead of the polishing

- **WHEN** a call of `polish_blade` succeeds in a run
- **THEN** the run did not call `stamp_mark` ahead of it

### Requirement: Register after stamping

Every stamped blade SHALL be registered.

#### Scenario: Stamping is followed by registering

- **WHEN** a call of `stamp_mark` succeeds in a run
- **THEN** `register_blade` follows at some point in the same run

### Requirement: Requests

The assistant SHALL handle the requests below as described.

#### Scenario: Example: an edge is ground

- **WHEN** ines asks to grind the edge of blade k3
- **THEN** `grind_edge` is called once
- **AND** the answer gives the angle of the edge
