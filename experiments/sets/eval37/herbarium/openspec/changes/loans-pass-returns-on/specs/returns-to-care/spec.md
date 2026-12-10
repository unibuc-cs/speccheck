# Returned sheets go on to the care assistant

## Purpose

Returned sheets wait in the freezer until a second request sends them to the care assistant. With this change the
loans assistant gives the sheets of a received loan to the care assistant in the same request. The loans assistant is
marked `hands_over` for that, as the front assistant is.

## ADDED Requirements

### Requirement: The loans assistant gives returned sheets to the care assistant

After a loan was received back, the loans assistant SHALL hand its sheets over to the care assistant, in the same
request.

#### Scenario: The loans assistant hands the sheets over

- **WHEN** a call of `receive_loan` by the loans assistant succeeds
- **THEN** the loans assistant hands the returned sheets over to the care assistant
- **AND** the care assistant starts its turn later in the same request

#### Scenario: The care assistant shelves what came back

- **WHEN** the care assistant starts its turn in a request in which a call of `receive_loan` succeeded for a loan
- **THEN** the care assistant makes a successful call of `shelve_sheet` for a sheet of that loan
