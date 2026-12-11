# A sheet that a loan waits for goes to the loans assistant

## Purpose

A sheet that comes out of the freezer for a loan sits in its cabinet until the loans assistant looks for it. When the
care assistant has shelved a sheet that an open loan waits for, it hands the sheet over to the loans assistant.

## ADDED Requirements

### Requirement: A shelved sheet goes to the loan that waits for it

After the care assistant shelved a sheet that an open loan waits for, it SHALL hand the sheet over to the loans
assistant, in the same request.

#### Scenario: The care assistant hands the sheet over

- **WHEN** a call of `shelve_sheet` by the care assistant succeeds for a sheet that an open loan waits for
- **THEN** the care assistant hands the sheet over to the loans assistant in the same request

#### Scenario: The sheet goes on the loan

- **WHEN** the loans assistant gets such a sheet from the care assistant
- **THEN** it makes a successful call of `add_to_loan` for the sheet
