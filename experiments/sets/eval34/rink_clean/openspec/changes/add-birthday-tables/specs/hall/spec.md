## ADDED Requirements

### Requirement: Birthday tables

The system SHALL take bookings for birthday tables.

#### Scenario: Table free

- **WHEN** a parent asks for a birthday table
- **AND** a table is free
- **THEN** the system reserves the table for the parent

#### Scenario: No table free

- **WHEN** a parent asks for a birthday table
- **AND** no table is free
- **THEN** the system proposes another day to the parent
