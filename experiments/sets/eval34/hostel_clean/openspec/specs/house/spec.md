# house Specification

## Purpose

Bicycles, noise, packed lunches, and notices.

## Requirements

### Requirement: Bicycles

The system SHALL lend bicycles.

#### Scenario: Bicycle in the shed

- **WHEN** a guest asks for a bicycle
- **AND** a bicycle is in the shed
- **THEN** the system gives the guest the key of a bicycle

#### Scenario: No bicycle in the shed

- **WHEN** a guest asks for a bicycle
- **AND** no bicycle is in the shed
- **THEN** the system puts the guest on the bicycle list

### Requirement: Noise

The system SHALL act on noise at night.

#### Scenario: Second noise report

- **WHEN** a guest is reported for noise for the second time
- **THEN** the system informs the warden

### Requirement: Fire drill

The system SHALL announce fire drills.

#### Scenario: Drill running

- **WHEN** a fire drill is running
- **THEN** the system shows a notice at the reception
