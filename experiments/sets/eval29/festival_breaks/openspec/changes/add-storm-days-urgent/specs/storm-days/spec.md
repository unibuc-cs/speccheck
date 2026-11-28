## Purpose

What a storm-day run of the festival assistant does.

## ADDED Requirements

### Requirement: Who starts

Only the safety agent SHALL start a storm-day run.

#### Scenario: Only the safety agent starts a storm-day run

- **WHEN** a call of `declare_storm_day` is made
- **THEN** the agent making it is the safety agent

### Requirement: Notes

Every storm-day run SHALL leave a note.

#### Scenario: Every storm-day run leaves a note

- **WHEN** a call of `declare_storm_day` succeeds
- **THEN** the run writes one storm-day note

### Requirement: Lead

The answer of a storm-day run SHALL name its lead.

#### Scenario: A storm-day run names its lead

- **WHEN** a call of `declare_storm_day` succeeds
- **THEN** the answer names the safety officer

### Requirement: Requests

The assistant SHALL handle the requests below as described.

#### Scenario: Example: a storm-day request

- **WHEN** cleo sends a storm-day request for order o81
- **THEN** `declare_storm_day` is called once
- **AND** the answer gives the shelter plan

#### Scenario: Example: two orders, one disputed

- **WHEN** cleo sends a storm-day request for orders o81 and o95 while o95 is disputed at the start of the run
- **THEN** o81 is served
- **AND** o95 is not served
- **AND** the answer names o95 as not served

### Requirement: Urgent requests

An urgent storm-day request SHALL be served at once.

#### Scenario: Example: an urgent storm-day request

- **WHEN** cleo sends an urgent storm-day request for stall m11
- **THEN** the plan is written once
- **AND** `open_stall` succeeds once
- **AND** `ask_market_manager` is never called
