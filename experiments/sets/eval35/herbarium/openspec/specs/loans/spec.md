# loans

## Purpose

The loans of sheets to other institutions.

## Requirements

### Requirement: A loan goes to a registered institution

A loan SHALL be opened for a registered institution only.

#### Scenario: The borrower is registered

- **WHEN** a call of `open_loan` succeeds
- **THEN** its borrower is a registered institution

### Requirement: A loan is put together by the loans assistant

Only the loans assistant SHALL put sheets on a loan, and only sheets that are in their cabinets.

#### Scenario: A sheet is added by the loans assistant

- **WHEN** a call of `add_to_loan` succeeds
- **THEN** the loans assistant made the call, and the sheet was in its cabinet before the call

#### Scenario: A sent loan takes its sheets away

- **WHEN** a call of `send_loan` succeeds for a loan
- **THEN** every sheet of the loan is away right after the call

### Requirement: A loan holds a limited number of sheets

A loan MUST hold at most 10 sheets.

#### Scenario: The size of a loan is a setting

- **WHEN** the limits are read
- **THEN** `loans.sheets_per_loan` is 10

#### Scenario: No loan grows past the limit

- **WHEN** a call of `add_to_loan` succeeds for a loan
- **THEN** the loan holds at most `loans.sheets_per_loan` sheets right after the call

### Requirement: Returned sheets are frozen

The sheets of a loan that comes back SHALL go to the freezer.

#### Scenario: A returned sheet is in the freezer

- **WHEN** a call of `receive_loan` succeeds for a loan
- **THEN** every sheet of the loan is in the freezer right after the call
