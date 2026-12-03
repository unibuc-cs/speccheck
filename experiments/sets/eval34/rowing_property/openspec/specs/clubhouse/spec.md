# clubhouse Specification

## Purpose

Oars, capsizes, rowing machines, and notices.

## Requirements

### Requirement: Oars

The system SHALL hand out oars.

#### Scenario: Oars on the rack

- **WHEN** a crew asks for oars
- **AND** a set of oars is on the rack
- **THEN** the system hands a set of oars to the crew

#### Scenario: No oars on the rack

- **WHEN** a crew asks for oars
- **AND** no set of oars is on the rack
- **THEN** the system informs the boatman

### Requirement: Capsizes

The system SHALL act on capsizes.

#### Scenario: Second capsize

- **WHEN** a crew capsizes for the second time in a season
- **THEN** the system books a safety course for the crew

### Requirement: High water

The system SHALL announce high water.

#### Scenario: River in flood

- **WHEN** the river is in flood
- **THEN** the system shows a red flag on the club screen
