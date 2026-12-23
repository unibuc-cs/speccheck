# room-bookings Specification

## Purpose

How the hotel books its rooms.

## Requirements

### Requirement: Family rooms

A late cancellation of a family room SHALL cost nothing.

#### Scenario: Family room cancelled free

- **WHEN** a family room is cancelled late
- **THEN** the hotel charges no cancellation fee

### Requirement: Check-in

Every guest SHALL get a key.

#### Scenario: Key handed over

- **WHEN** a guest checks in
- **THEN** the desk hands over the room key

### Requirement: Breakfast

Breakfast SHALL be booked ahead.

#### Scenario: Guest on the list

- **WHEN** a guest books breakfast
- **THEN** the kitchen adds the guest to the breakfast list
