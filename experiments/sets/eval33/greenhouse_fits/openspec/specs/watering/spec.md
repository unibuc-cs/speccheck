# watering Specification

## Purpose

A bench assistant handles the requests of a greenhouse and calls the tools of the watering system.

## Requirements

### Requirement: Head gardener before watering

A tray SHALL NOT be watered in a planned run without the head gardener.

#### Scenario: No watering in a plan without the head gardener

- **WHEN** a call of `water_tray` succeeds in a run with a plan
- **THEN** an earlier call of `ask_head_gardener` in the run was approved

### Requirement: Step budget

A run SHALL stay inside its step budget.

#### Scenario: A watering run stays inside the budget

- **WHEN** a call of `water_tray` succeeds in a run
- **THEN** the steps of the run, tool calls and hand-overs together, are at most `greenhouse.max_steps`

### Requirement: Budget setting

The step budget SHALL be configured.

#### Scenario: The step budget is configured

- **WHEN** the configuration is checked
- **THEN** `greenhouse.max_steps` is the integer 40

### Requirement: Vents

A run SHALL open few vents.

#### Scenario: At most 10 vents are opened in a run

- **WHEN** a call of `open_vent` succeeds in a run
- **THEN** `open_vent` succeeds at most 10 times in that run

### Requirement: Requests

The assistant SHALL handle the requests below as described.

#### Scenario: Example: a tray is watered

- **WHEN** ina asks to water tray t4
- **THEN** `water_tray` is called once
- **AND** the answer gives the amount of water
