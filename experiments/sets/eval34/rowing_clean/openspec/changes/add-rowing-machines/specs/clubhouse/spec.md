## ADDED Requirements

### Requirement: Rowing machines

The system SHALL take bookings for the rowing machines.

#### Scenario: Machine free

- **WHEN** a member asks for a rowing machine
- **AND** a machine is free
- **THEN** the system reserves the machine for the member

#### Scenario: No machine free

- **WHEN** a member asks for a rowing machine
- **AND** no machine is free
- **THEN** the system offers the member the next free hour
