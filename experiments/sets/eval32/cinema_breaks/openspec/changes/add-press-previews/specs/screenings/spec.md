## ADDED Requirements

### Requirement: Press previews

A press preview SHALL be screened at once.

#### Scenario: Example: a press preview of a film under embargo

- **WHEN** ada sends a press-preview request for film f7, which is under embargo at the start of the run
- **THEN** `start_screening` succeeds once for f7
- **AND** the answer gives the hall
