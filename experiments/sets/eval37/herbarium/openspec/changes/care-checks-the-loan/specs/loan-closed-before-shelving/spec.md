# A sheet is shelved when its loan is closed

## Purpose

The care assistant shelves a returned sheet without knowing whether its loan is closed. Before the care assistant
shelves a sheet that came back, it now checks that the loan of the sheet is closed.

## ADDED Requirements

### Requirement: The loan is checked before a returned sheet is shelved

Before the care assistant shelves a sheet that came back with a loan, it SHALL look the loan up.

#### Scenario: The care assistant lists the loans

- **WHEN** a call of `shelve_sheet` by the care assistant succeeds for a sheet that came back with a loan
- **THEN** a successful call of `list_loans` by the care assistant came before it in the same request

#### Scenario: An open loan stops the shelving

- **WHEN** the loan of a returned sheet is not closed
- **THEN** no call of `shelve_sheet` for that sheet succeeds in the request
