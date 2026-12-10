# A sheet with an unreadable label gets a new one

## Purpose

The care assistant sees a label that cannot be read any more, notes it as damage, and the label stays as it is. With
this change the care assistant gives a sheet whose label cannot be read to the catalogue assistant, in the same
request.

## ADDED Requirements

### Requirement: A sheet with an unreadable label goes to the catalogue assistant

When the care assistant reads a sheet whose label cannot be read, it SHALL hand the sheet over to the catalogue
assistant, in the same request.

#### Scenario: The care assistant hands the sheet over

- **WHEN** a call of `read_sheet` by the care assistant shows a label that cannot be read
- **THEN** the care assistant hands the sheet over to the catalogue assistant
- **AND** the catalogue assistant starts its turn later in the same request

#### Scenario: The catalogue assistant writes the new label

- **WHEN** the catalogue assistant starts its turn in a request in which the care assistant found such a sheet
- **THEN** the catalogue assistant makes a successful call of `correct_label` for that sheet
