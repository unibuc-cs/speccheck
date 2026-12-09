## MODIFIED Requirements

### Requirement: A loan is put together by the loans assistant

Only the loans assistant and the catalogue assistant SHALL put sheets on a loan, and only sheets that are in their
cabinets.

#### Scenario: A sheet is added by the loans assistant

- **WHEN** a call of `add_to_loan` succeeds
- **THEN** the loans assistant or the catalogue assistant made the call, and the sheet was in its cabinet before the
  call

#### Scenario: A sent loan takes its sheets away

- **WHEN** a call of `send_loan` succeeds for a loan
- **THEN** every sheet of the loan is away right after the call
