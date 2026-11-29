## Purpose

What a weekend run of the brewery assistant does.

## ADDED Requirements

### Requirement: Notes

Every weekend run SHALL leave a note.

#### Scenario: Every weekend run leaves a note

- **WHEN** a call of `open_weekend_shift` succeeds
- **THEN** the run writes one weekend note

### Requirement: Requests

The assistant SHALL handle the requests below as described.

#### Scenario: Example: a weekend request

- **WHEN** ida sends a weekend request for batch b12
- **THEN** `open_weekend_shift` is called once
- **AND** the answer gives the shift number

### Requirement: Who works

In a weekend run the weekend agent SHALL call `fill_batch`.

#### Scenario: The weekend agent calls fill_batch in a weekend run

- **WHEN** a call of `fill_batch` is made in a weekend run
- **THEN** the agent making it is the weekend agent
