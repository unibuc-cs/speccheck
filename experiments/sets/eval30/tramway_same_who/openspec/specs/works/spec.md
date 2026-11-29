# works Specification

## Purpose

What the tramway assistant does for track works.

## Requirements

### Requirement: Who calls

Only the works agent SHALL call `close_track` or `hire_crew`.

#### Scenario: Only the works agent calls close_track

- **WHEN** a call of `close_track` or `hire_crew` is made
- **THEN** the agent making it is the works agent

### Requirement: Tokens

A call of `close_track` SHALL carry the token of the works manager.

#### Scenario: A call of close_track carries the token of the works manager

- **WHEN** a call of `close_track` is made
- **THEN** it carries the token of the works manager

### Requirement: Approval

A call of `close_track` in a planned run SHALL need the works manager.

#### Scenario: No close_track in a plan without the works manager

- **WHEN** a call of `close_track` succeeds in a run with a plan
- **THEN** an earlier call of `ask_works_manager` in the run was approved

### Requirement: Confirmations

The signal box SHALL get a confirmation.

#### Scenario: A confirmation for the signal box

- **WHEN** a call of `close_track` succeeds
- **THEN** the signal box is sent a confirmation

### Requirement: Records

Every successful `close_track` SHALL be recorded.

#### Scenario: Every close_track is recorded

- **WHEN** a call of `close_track` succeeds
- **THEN** the run writes one works record that names the track

### Requirement: Requests

The assistant SHALL handle the requests below as described.

#### Scenario: Example: otto asks to close track k5

- **WHEN** otto asks to close track k5
- **THEN** `close_track` is called once
- **AND** the answer gives the closure time
