## ADDED Requirements

### Requirement: Test bars

A test bar SHALL be poured from the small ladle.

#### Scenario: Example: a test bar

- **WHEN** ravi sends a test-bar request for mould m17
- **THEN** `pour_mould` succeeds once
- **AND** the answer names the small ladle
