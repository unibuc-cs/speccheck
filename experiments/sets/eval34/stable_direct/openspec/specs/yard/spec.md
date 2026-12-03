# yard Specification

## Purpose

Saddles, falls, the farrier, and notices.

## Requirements

### Requirement: Saddles

The system SHALL lend saddles.

#### Scenario: Saddle on the rack

- **WHEN** a rider asks for a saddle
- **AND** a saddle of the size is on the rack
- **THEN** the system hands the saddle to the rider

#### Scenario: No saddle on the rack

- **WHEN** a rider asks for a saddle
- **AND** no saddle of the size is on the rack
- **THEN** the system orders a saddle from the saddler

### Requirement: Falls

The system SHALL act on falls.

#### Scenario: Second fall

- **WHEN** a rider falls for the second time in a month
- **THEN** the system books a balance lesson for the rider

### Requirement: Farrier day

The system SHALL announce the farrier.

#### Scenario: Farrier at work

- **WHEN** the farrier is shoeing the horses
- **THEN** the system shows a notice at the yard gate
