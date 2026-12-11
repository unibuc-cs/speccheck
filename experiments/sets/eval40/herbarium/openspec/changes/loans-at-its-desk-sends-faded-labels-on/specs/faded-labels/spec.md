# A returned sheet with a faded label gets a new one

## Purpose

A sheet that comes back from a loan with a faded label goes back to its cabinet as it is. With this change the loans
assistant, at its desk, hands a returned sheet whose label has faded over to the catalogue assistant.

## ADDED Requirements

### Requirement: A faded label is renewed after a loan

When a returned loan holds a sheet whose label has faded, the loans assistant SHALL hand that sheet over to the
catalogue assistant, in the same request.

#### Scenario: The loans assistant hands the sheet over

- **WHEN** a call of `receive_loan` by the loans assistant succeeds and a sheet of the loan has a faded label
- **THEN** the loans assistant hands that sheet over to the catalogue assistant in the same request

#### Scenario: The label is renewed

- **WHEN** the catalogue assistant gets such a sheet from the loans assistant
- **THEN** it makes a successful call of `correct_label` for the sheet
