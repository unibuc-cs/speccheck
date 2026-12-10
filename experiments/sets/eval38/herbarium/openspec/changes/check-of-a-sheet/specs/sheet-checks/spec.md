# A sheet is checked on request

## Purpose

A visitor points at a sheet that looks damaged or wrongly named, and there is no request that looks into both. A check
of a sheet: the front assistant hands the work over to the care assistant and to the catalogue assistant. The sheet is
read, damage on it is noted, and a wrong label is corrected. No tool and no assistant is added.

## ADDED Requirements

### Requirement: A sheet is checked on request

For a request to check a sheet the front assistant SHALL hand the work over to the care assistant and to the catalogue
assistant.

#### Scenario: A damaged sheet with a wrong label

- **WHEN** a request asks to check a sheet that is damaged and whose label names another species
- **THEN** the sheet is read, the damage is reported, and the label is corrected
- **AND** the answer names the sheet

#### Scenario: A sheet that is away is not checked

- **WHEN** the first scenario's request names a sheet that is away on a loan
- **THEN** nothing is reported or corrected, and the answer says that the sheet is away

### Requirement: A sheet is read before anything is written

In a check no note and no label SHALL be written for a sheet before the sheet was read.

#### Scenario: The reading comes first

- **WHEN** a call of `report_damage` or of `correct_label` succeeds in a check
- **THEN** a successful call of `read_sheet` for the same sheet came before it in the request
