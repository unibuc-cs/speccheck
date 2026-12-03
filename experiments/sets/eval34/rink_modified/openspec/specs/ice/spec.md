# ice Specification

## Purpose

Skaters come to a public ice rink and skate.

## Requirements

### Requirement: Entry with room on the ice

The system SHALL let a skater in when the ice has room.

#### Scenario: Room on the ice

- **WHEN** a skater shows a ticket at the door
- **AND** the ice has room
- **THEN** the system lets the skater onto the ice

### Requirement: Entry when the ice is full

The system SHALL give a later time when the ice is full.

#### Scenario: Ice full

- **WHEN** a skater shows a ticket at the door
- **AND** the ice has no room
- **THEN** the system gives the skater a later time slot

### Requirement: Resurfacing

The system SHALL keep the ice smooth.

#### Scenario: Session ends

- **WHEN** a skating session ends
- **THEN** the system sends the ice machine onto the ice
