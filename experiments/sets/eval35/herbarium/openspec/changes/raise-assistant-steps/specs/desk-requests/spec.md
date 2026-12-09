## MODIFIED Requirements

### Requirement: The limits are settings

An assistant MUST have 12 steps in a request and a request 14, and a request MUST allow 4 hand-overs.

#### Scenario: The steps of an assistant are limited

- **WHEN** the limits are read
- **THEN** `steps.per_assistant` is 12

#### Scenario: The steps of a request are limited

- **WHEN** the limits are read
- **THEN** `steps.per_request` is 14

#### Scenario: The hand-overs of a request are limited

- **WHEN** the limits are read
- **THEN** `steps.hand_overs` is 4
