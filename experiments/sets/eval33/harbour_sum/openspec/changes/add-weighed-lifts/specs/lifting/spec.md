## ADDED Requirements

### Requirement: Weighed lifts

A weighed request SHALL weigh and lift every container.

#### Scenario: Up to 30 containers are weighed and lifted

- **WHEN** olaf sends a weighed request for k containers of a stack
- **AND** k is between 1 and 30
- **THEN** `weigh_container` succeeds k times
- **AND** `lift_container` succeeds k times
