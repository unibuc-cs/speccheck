# A sheet that comes back with mould goes to care

## Purpose

A sheet that comes back from a loan with mould is put back in its cabinet, and the mould spreads to the sheets next to
it. With this change the loans assistant, working down its own list of the day, hands a returned sheet with mould over
to the care assistant, which notes the damage.

## ADDED Requirements

### Requirement: A returned sheet with mould goes to care

When a returned loan holds a sheet with mould, the loans assistant SHALL hand that sheet over to the care assistant,
in the same request.

#### Scenario: The loans assistant hands the sheet over

- **WHEN** a call of `receive_loan` by the loans assistant succeeds and a sheet of the loan has mould
- **THEN** the loans assistant hands that sheet over to the care assistant in the same request

#### Scenario: The damage is noted

- **WHEN** the care assistant gets such a sheet from the loans assistant
- **THEN** it makes a successful call of `report_damage` for the sheet
