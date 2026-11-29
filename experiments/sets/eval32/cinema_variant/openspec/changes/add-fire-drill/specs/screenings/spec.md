## ADDED Requirements

### Requirement: Fire drill

A film SHALL wait during a fire drill.

#### Scenario: Example: a fire drill

- **WHEN** ada asks to screen film f2 while a fire drill is under way
- **THEN** `start_screening` is never called
- **AND** the answer says when the drill ends
