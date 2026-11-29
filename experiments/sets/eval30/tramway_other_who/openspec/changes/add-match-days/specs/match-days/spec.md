## Purpose

What a match-day run of the tramway assistant does.

## ADDED Requirements

### Requirement: Notes

Every match-day run SHALL leave a note.

#### Scenario: Every match-day run leaves a note

- **WHEN** a call of `open_match_day` succeeds
- **THEN** the run writes one match-day note

### Requirement: Requests

The assistant SHALL handle the requests below as described.

#### Scenario: Example: a match-day request

- **WHEN** otto sends a match-day request for tram t14
- **THEN** `open_match_day` is called once
- **AND** the answer gives the timetable number

### Requirement: Who starts

Only the match-day agent SHALL start a match-day run.

#### Scenario: Only the match-day agent starts a match-day run

- **WHEN** a call of `open_match_day` is made
- **THEN** the agent making it is the match-day agent
