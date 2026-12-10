# The sheets of a species are shelved together

## Purpose

The care assistant shelves the sheets that a request names, and the other sheets of the species stay in the freezer
until somebody asks. When the care assistant shelves a sheet, it now finds the other sheets of the species and shelves
those that wait in the freezer as well.

## ADDED Requirements

### Requirement: The sheets of a species are shelved together

Before the care assistant shelves a sheet, it SHALL find the sheets of the species of that sheet.

#### Scenario: The care assistant finds the sheets

- **WHEN** a call of `shelve_sheet` by the care assistant succeeds for a sheet
- **THEN** a successful call of `find_sheets` by the care assistant for the species of that sheet came before it in
  the request

#### Scenario: A sheet in its cabinet is left where it is

- **WHEN** the sheets that the care assistant found include one that is in its cabinet
- **THEN** no call of `shelve_sheet` is made for that sheet
