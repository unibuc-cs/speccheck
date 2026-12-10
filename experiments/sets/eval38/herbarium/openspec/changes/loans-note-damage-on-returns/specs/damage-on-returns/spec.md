# Damage on a returned sheet is noted at once

## Purpose

A sheet that comes back from a loan with a torn label is frozen and shelved, and the damage is found at the next loan.
When a loan comes back, the loans assistant notes the damage on each sheet that has any, and gives the damaged sheets
to the care assistant in the same request.

## ADDED Requirements

### Requirement: Damage on a returned sheet is noted at once

After a loan was received back, the loans assistant SHALL write a note about the damage of each of its sheets that is
damaged.

#### Scenario: The loans assistant notes the damage

- **WHEN** a call of `receive_loan` by the loans assistant succeeds for a loan with a damaged sheet
- **THEN** the loans assistant makes a successful call of `report_damage` for that sheet

### Requirement: A damaged sheet goes to the care assistant

After a loan with a damaged sheet was received back, the loans assistant SHALL hand that sheet over to the care
assistant, in the same request.

#### Scenario: The loans assistant hands the sheet over

- **WHEN** a call of `receive_loan` by the loans assistant succeeds for a loan with a damaged sheet
- **THEN** the loans assistant hands the damaged sheet over to the care assistant
- **AND** the care assistant starts its turn later in the same request

#### Scenario: The care assistant reads the sheet

- **WHEN** the care assistant starts its turn after such a hand-over
- **THEN** the care assistant makes a successful call of `read_sheet` for that sheet
