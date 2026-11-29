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

In a salvage run a call of `grade_boards` SHALL carry the token of the mill owner.

#### Scenario: A call of grade_boards in a salvage run carries the token of the mill owner

- **WHEN** a call of `grade_boards` is made in a salvage run
- **THEN** it carries the token of the mill owner
