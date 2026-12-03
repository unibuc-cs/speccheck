# boats Specification

## Purpose

Members of a rowing club take boats out on the river.

## Requirements

### Requirement: Outing with a free boat

The system SHALL give a boat to the crew that asks for one.

#### Scenario: Boat free

- **WHEN** a crew asks for a boat
- **AND** a boat of the class is free
- **THEN** the system signs the boat out to the crew

### Requirement: Outing when no boat is free

The system SHALL let crews wait for a boat.

#### Scenario: No boat free

- **WHEN** a crew asks for a boat
- **AND** no boat of the class is free
- **THEN** the system puts the crew on the boat list

### Requirement: Return

The system SHALL look after a boat that comes back.

#### Scenario: Boat comes back

- **WHEN** a boat comes back to the landing stage
- **THEN** the system asks the crew to wash the boat
