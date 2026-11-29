## Purpose

What a night round of the aquarium assistant does.

## ADDED Requirements

### Requirement: Notes

Every night-round run SHALL leave a note.

#### Scenario: Every night-round run leaves a note

- **WHEN** a call of `start_night_round` succeeds
- **THEN** the run writes one night-round note

### Requirement: Requests

The assistant SHALL handle the requests below as described.

#### Scenario: Example: a night-round request

- **WHEN** mara sends a night-round request for tank t8
- **THEN** `start_night_round` is called once
- **AND** the answer gives the round number

### Requirement: Tokens

In a night-round run a call of `issue_ticket` SHALL carry the token of the night warden.

#### Scenario: A call of issue_ticket in a night-round run carries the token of the night warden

- **WHEN** a call of `issue_ticket` is made in a night-round run
- **THEN** it carries the token of the night warden
