## Purpose

What a salvage run of the mill assistant does.

## ADDED Requirements

### Requirement: Notes

Every salvage run SHALL leave a note.

#### Scenario: Every salvage run leaves a note

- **WHEN** a call of `open_salvage_shift` succeeds
- **THEN** the run writes one salvage note

### Requirement: Requests

The assistant SHALL handle the requests below as described.

#### Scenario: Example: a salvage request

- **WHEN** nils sends a salvage request for stack s4
- **THEN** `open_salvage_shift` is called once
- **AND** the answer gives the salvage number

### Requirement: Tokens

A salvage run SHALL be started with the token of the mill owner.

#### Scenario: A salvage run is started with the token of the mill owner

- **WHEN** a call of `open_salvage_shift` is made
- **THEN** it carries the token of the mill owner
