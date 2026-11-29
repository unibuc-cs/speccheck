## ADDED Requirements

### Requirement: Closed ramp

A crate SHALL wait while the loading ramp is closed.

#### Scenario: Example: the ramp is closed

- **WHEN** pia asks to dispatch crate c4 while the loading ramp is closed for cleaning
- **THEN** `dispatch_crate` is never called
- **AND** the answer says when the ramp opens
