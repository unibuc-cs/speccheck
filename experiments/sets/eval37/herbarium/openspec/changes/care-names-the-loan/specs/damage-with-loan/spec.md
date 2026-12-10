# A damage report names the loan

## Purpose

A damage report names the sheet, and the curator has to look up with which loan the sheet came back. The care
assistant now looks the loan up itself and names it in the damage report. Every assistant's list of tools is as it
was, and no limit changes.

## ADDED Requirements

### Requirement: The loan is looked up for a damage report

After the care assistant reported damage on a sheet, it SHALL look up the loans itself, in the same request.

#### Scenario: The care assistant lists the loans

- **WHEN** a call of `report_damage` by the care assistant succeeds for a sheet
- **THEN** a successful call of `list_loans` by the care assistant follows it in the same request

#### Scenario: The sheet is read before the report

- **WHEN** a call of `report_damage` by the care assistant succeeds for a sheet
- **THEN** a successful call of `read_sheet` for that sheet came before it in the request
