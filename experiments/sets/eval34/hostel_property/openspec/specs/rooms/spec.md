# rooms Specification

## Purpose

Guests check in at a hostel and get a bed.

## Requirements

### Requirement: Check-in with a free bed

The system SHALL give a bed to the guest who checks in.

#### Scenario: Bed free

- **WHEN** a guest checks in
- **AND** a bed is free
- **THEN** the system gives the guest a bed card

### Requirement: Check-in when the hostel is full

The system SHALL find another place when the hostel is full.

#### Scenario: No bed free

- **WHEN** a guest checks in
- **AND** no bed is free
- **THEN** the system books the guest into the partner hostel

### Requirement: Departure

The system SHALL close a stay.

#### Scenario: Guest checks out

- **WHEN** a guest checks out
- **THEN** the system sends the bed linen of the guest to the wash
