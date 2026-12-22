# processing Specification

## Purpose

A factory assistant handles the requests of a tea factory and calls the tools of its processing hall.

## Requirements

### Requirement: Tea master before tasting

Tea SHALL NOT be tasted in a planned run without the tea master.

#### Scenario: No tasting in a plan without the tea master

- **WHEN** a call of `taste_tea` succeeds in a run with a plan
- **THEN** an earlier call of `ask_tea_master` in the run was approved

### Requirement: Withering before rolling

Leaves SHALL be withered before they are rolled.

#### Scenario: Rolled leaves were withered

- **WHEN** a call of `roll_leaves` succeeds in a run
- **THEN** the run already contains a successful call of `wither_leaves`

### Requirement: Tasting before packing

Tea SHALL NOT be packed before it is tasted.

#### Scenario: Nothing is packed before the tasting

- **WHEN** a call of `taste_tea` succeeds in a run
- **THEN** `pack_tea` did not happen before it in that run

### Requirement: Sealing after packing

Packed tea SHALL be sealed.

#### Scenario: Packing is followed by sealing

- **WHEN** a call of `pack_tea` succeeds in a run
- **THEN** `seal_tin` must be called subsequently in the run

### Requirement: Requests

The assistant SHALL handle the requests below as described.

#### Scenario: Example: leaves are rolled

- **WHEN** mira asks to roll lot l6
- **THEN** `roll_leaves` is called once
- **AND** the answer gives the weight of the lot
