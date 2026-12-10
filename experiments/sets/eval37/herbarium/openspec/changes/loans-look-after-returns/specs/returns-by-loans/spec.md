# Returned sheets are looked after on receipt

## Purpose

A sheet that comes back damaged lies in the freezer until the care assistant gets the request. With this change the
loans assistant reports the damage of a returned sheet when it receives the loan, and puts the sound sheets back into
their cabinets. The loans assistant's list of tools gets `report_damage`. Nothing else changes in `desk.py`.

## ADDED Requirements

### Requirement: Damage is reported on receipt

When a loan comes back with a damaged sheet, the loans assistant SHALL report the damage itself.

#### Scenario: The loans assistant reports the damage

- **WHEN** a call of `receive_loan` by the loans assistant succeeds for a loan with a damaged sheet
- **THEN** a successful call of `report_damage` by the loans assistant for that sheet follows it in the same request

### Requirement: Sound sheets go back to their cabinets

The loans assistant SHALL shelve the sound sheets of a returned loan itself.

#### Scenario: The loans assistant shelves the sheets

- **WHEN** a call of `receive_loan` by the loans assistant succeeds for a loan
- **THEN** a successful call of `shelve_sheet` by the loans assistant for a sound sheet of that loan follows it in the
  same request
