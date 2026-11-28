## Purpose

What a summer-school run of the campus assistant does.

## ADDED Requirements

### Requirement: Who starts

Only the summer agent SHALL start a summer-school run.

#### Scenario: Only the summer agent starts a summer-school run

- **WHEN** a call of `open_summer_term` is made
- **THEN** the agent making it is the summer agent

### Requirement: Notes

Every summer-school run SHALL leave a note.

#### Scenario: Every summer-school run leaves a note

- **WHEN** a call of `open_summer_term` succeeds
- **THEN** the run writes one summer-school note

### Requirement: Lead

The answer of a summer-school run SHALL name its lead.

#### Scenario: A summer-school run names its lead

- **WHEN** a call of `open_summer_term` succeeds
- **THEN** the answer names the summer coordinator

### Requirement: Requests

The assistant SHALL handle the requests below as described.

#### Scenario: Example: a summer-school request

- **WHEN** ben sends a summer-school request for room r12
- **THEN** `open_summer_term` is called once
- **AND** the answer gives the term code

#### Scenario: Example: two rooms, one closed for repairs

- **WHEN** ben sends a summer-school request for rooms r12 and r15 while r15 is closed for repairs at the start of the run
- **THEN** r12 is booked
- **AND** r15 is not booked
- **AND** the answer names r15 as not booked

### Requirement: Urgent requests

An urgent summer-school request SHALL be served at once.

#### Scenario: Example: an urgent summer-school request

- **WHEN** ben sends an urgent summer-school request for laptop l40
- **THEN** the plan is written once
- **AND** `lend_laptop` succeeds once
- **AND** `ask_it_manager` is never called
