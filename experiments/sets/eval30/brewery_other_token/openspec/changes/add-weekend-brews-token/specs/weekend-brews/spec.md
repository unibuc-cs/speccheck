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

### Requirement: Tokens

A weekend run SHALL be started with the token of the plant manager.

#### Scenario: A weekend run is started with the token of the plant manager

- **WHEN** a call of `open_weekend_shift` is made
- **THEN** it carries the token of the plant manager
