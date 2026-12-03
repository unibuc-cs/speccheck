# hall Specification

## Purpose

Sharpening, late returns, parties, and notices.

## Requirements

### Requirement: Sharpening

The system SHALL sharpen skates.

#### Scenario: Grinder free

- **WHEN** a skater hands in skates
- **AND** the grinder is free
- **THEN** the system sharpens the skates at once

#### Scenario: Grinder busy

- **WHEN** a skater hands in skates
- **AND** the grinder is not free
- **THEN** the system gives the skater a collection time

### Requirement: Late returns

The system SHALL act on late returns.

#### Scenario: Second late return

- **WHEN** a skater returns hired skates late for the second time
- **THEN** the system asks the skater for a deposit

### Requirement: Line painting

The system SHALL announce the painting of the lines.

#### Scenario: Lines being painted

- **WHEN** the lines of the ice are being painted
- **THEN** the system shows a notice at the door
