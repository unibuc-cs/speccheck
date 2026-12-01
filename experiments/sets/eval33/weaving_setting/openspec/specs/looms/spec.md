# looms Specification

## Purpose

A loom assistant handles the requests of a weaving mill and calls the tools of the loom system.

## Requirements

### Requirement: Mill foreman before a roll

A roll SHALL NOT be started in a planned run without the mill foreman.

#### Scenario: No roll in a plan without the mill foreman

- **WHEN** a call of `start_roll` succeeds in a run with a plan
- **THEN** an earlier call of `ask_mill_foreman` in the run was approved

### Requirement: Action budget

A run SHALL have few actions.

#### Scenario: A weaving run has at most 36 actions

- **WHEN** a call of `start_roll` succeeds in a run
- **THEN** the run has at most 36 actions, where every tool call and every hand-over is an action

### Requirement: Shuttle changes

A run SHALL change the shuttle rarely.

#### Scenario: At most 15 shuttle changes in a run

- **WHEN** a call of `change_shuttle` succeeds in a run
- **THEN** `change_shuttle` succeeds at most 15 times in that run

### Requirement: Requests

The assistant SHALL handle the requests below as described.

#### Scenario: Example: a roll is started

- **WHEN** tomas asks to start roll r2
- **THEN** `start_roll` is called once
- **AND** the answer gives the length
