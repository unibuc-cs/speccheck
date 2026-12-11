# A new sheet that is damaged goes to care at once

## Purpose

A damaged sheet that comes into the collection is shelved like any other, and the damage is found months later. When
the catalogue assistant records a new sheet that is damaged, it hands the sheet over to the care assistant.

## ADDED Requirements

### Requirement: A damaged new sheet goes to care

After the catalogue assistant recorded a sheet that is damaged, it SHALL hand the sheet over to the care assistant, in
the same request.

#### Scenario: The catalogue assistant hands the sheet over

- **WHEN** a call of `record_sheet` by the catalogue assistant succeeds for a sheet that is damaged
- **THEN** the catalogue assistant hands the sheet over to the care assistant in the same request

#### Scenario: The damage is noted

- **WHEN** the care assistant gets such a sheet from the catalogue assistant
- **THEN** it makes a successful call of `report_damage` for the sheet
