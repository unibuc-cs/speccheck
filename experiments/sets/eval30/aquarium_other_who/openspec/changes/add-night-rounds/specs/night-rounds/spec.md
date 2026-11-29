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

### Requirement: Who starts

Only the night agent SHALL start a night-round run.

#### Scenario: Only the night agent starts a night-round run

- **WHEN** a call of `start_night_round` is made
- **THEN** the agent making it is the night agent
