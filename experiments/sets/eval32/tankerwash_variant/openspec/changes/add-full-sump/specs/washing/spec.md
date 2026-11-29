## ADDED Requirements

### Requirement: Full sump

A tanker SHALL wait while the waste sump is full.

#### Scenario: Example: the sump is full

- **WHEN** ida asks to wash tanker k2 while the waste sump is full
- **THEN** `start_wash` is never called
- **AND** the answer says when the sump is emptied
