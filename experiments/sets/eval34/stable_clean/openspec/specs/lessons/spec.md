# lessons Specification

## Purpose

Riders book and take lessons at a riding school.

## Requirements

### Requirement: Lesson with a free horse

The system SHALL give a horse to the rider who books a lesson.

#### Scenario: Horse free

- **WHEN** a rider books a lesson
- **AND** a horse is free at that hour
- **THEN** the system assigns the horse to the rider

### Requirement: Lesson when all horses are taken

The system SHALL offer another hour when no horse is free.

#### Scenario: No horse free

- **WHEN** a rider books a lesson
- **AND** no horse is free at that hour
- **THEN** the system offers the rider the next free hour

### Requirement: Return from a ride

The system SHALL look after a horse that comes back.

#### Scenario: Horse comes back

- **WHEN** a horse comes back from a ride
- **THEN** the system turns the horse out into the paddock
