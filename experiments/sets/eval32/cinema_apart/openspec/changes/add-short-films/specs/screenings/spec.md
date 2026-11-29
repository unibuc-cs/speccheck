## ADDED Requirements

### Requirement: Short films

A short film SHALL be screened in the small hall.

#### Scenario: Example: a short film

- **WHEN** ada sends a short-film request for film f5
- **THEN** `start_screening` succeeds once
- **AND** the answer names the small hall
