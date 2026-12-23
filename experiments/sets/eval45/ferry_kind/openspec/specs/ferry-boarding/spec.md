# ferry-boarding Specification

## Purpose

How vehicles and passengers board the ferry.

## Requirements

### Requirement: Motorbikes

A motorbike SHALL board without being weighed.

#### Scenario: Motorbikes not weighed

- **WHEN** a motorbike boards the ferry
- **THEN** the crew does not weigh the vehicle

### Requirement: Full deck

No vehicle SHALL board a full deck.

#### Scenario: Ramp closed

- **WHEN** the car deck is full
- **THEN** the crew closes the ramp

### Requirement: Tickets

Passengers SHALL show a ticket.

#### Scenario: Passenger let on

- **WHEN** a passenger shows a ticket
- **THEN** the crew lets the passenger on board
