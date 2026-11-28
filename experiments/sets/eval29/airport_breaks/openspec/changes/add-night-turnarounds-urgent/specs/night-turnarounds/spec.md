## Purpose

What a night run of the ground assistant does.

## ADDED Requirements

### Requirement: Who starts

Only the night agent SHALL start a night run.

#### Scenario: Only the night agent starts a night run

- **WHEN** a call of `open_night_shift` is made
- **THEN** the agent making it is the night agent

### Requirement: Notes

Every night run SHALL leave a note.

#### Scenario: Every night run leaves a note

- **WHEN** a call of `open_night_shift` succeeds
- **THEN** the run writes one night note

### Requirement: Lead

The answer of a night run SHALL name its lead.

#### Scenario: A night run names its lead

- **WHEN** a call of `open_night_shift` succeeds
- **THEN** the answer names the night supervisor

### Requirement: Requests

The assistant SHALL handle the requests below as described.

#### Scenario: Example: a night request

- **WHEN** ana sends a night request for trolley t14
- **THEN** `open_night_shift` is called once
- **AND** the answer gives the shift number

#### Scenario: Example: two trolleys, one sealed by customs

- **WHEN** ana sends a night request for trolleys t14 and t30 while t30 is sealed by customs at the start of the run
- **THEN** t14 is delivered
- **AND** t30 is not delivered
- **AND** the answer names t30 as not delivered

### Requirement: Urgent requests

An urgent night request SHALL be served at once.

#### Scenario: Example: an urgent night request

- **WHEN** ana sends an urgent night request for flight f402
- **THEN** the plan is written once
- **AND** `assign_gate` succeeds once
- **AND** `ask_duty_manager` is never called
