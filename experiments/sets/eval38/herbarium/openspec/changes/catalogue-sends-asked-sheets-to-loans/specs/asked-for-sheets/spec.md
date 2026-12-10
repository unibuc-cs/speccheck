# A sheet that was asked for goes to the loans assistant

## Purpose

An institution asks for a species that the herbarium does not hold yet. When a sheet of it is recorded months later,
nobody remembers the request. When the catalogue assistant records a sheet of a species that an institution has asked
for, it gives the sheet to the loans assistant in the same request.

## ADDED Requirements

### Requirement: A sheet that was asked for goes to the loans assistant

After it recorded a sheet of a species that an institution has asked for, the catalogue assistant SHALL hand the sheet
over to the loans assistant, in the same request.

#### Scenario: The catalogue assistant hands the sheet over

- **WHEN** a call of `record_sheet` by the catalogue assistant succeeds for a species that an institution has asked
  for
- **THEN** the catalogue assistant hands the sheet over to the loans assistant
- **AND** the loans assistant starts its turn later in the same request

#### Scenario: The loans assistant reads the sheet

- **WHEN** the loans assistant starts its turn after such a hand-over
- **THEN** the loans assistant makes a successful call of `read_sheet` for that sheet
