## ADDED Requirements

### Requirement: Trail rides

The system SHALL take bookings for trail rides.

#### Scenario: Guide free

- **WHEN** a rider asks for a trail ride
- **AND** a guide is free
- **THEN** the system books the ride with the guide

#### Scenario: No guide free

- **WHEN** a rider asks for a trail ride
- **AND** no guide is free
- **THEN** the system puts the rider on the trail list
