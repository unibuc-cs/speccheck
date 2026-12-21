## ADDED Requirements

### Requirement: Outage pages

An outage page SHALL be the last thing a run does.

#### Scenario: An outage page ends the run

- **WHEN** an outage page is created
- **THEN** it is published
- **AND** nothing else happens in the run after the publication
