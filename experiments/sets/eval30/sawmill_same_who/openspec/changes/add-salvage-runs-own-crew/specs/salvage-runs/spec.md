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

### Requirement: Who works

In a salvage run the salvage agent SHALL call `start_kiln`.

#### Scenario: The salvage agent calls start_kiln in a salvage run

- **WHEN** a call of `start_kiln` is made in a salvage run
- **THEN** the agent making it is the salvage agent
