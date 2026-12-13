# A loan may hold twelve sheets

## Purpose

A borrower who asks for eleven sheets of a genus gets them in two loans, with two sets of papers. With this change a
loan may hold 12 sheets instead of 10 (`loans.sheets_per_loan`). The steps of an assistant stay as they are.

## ADDED Requirements

### Requirement: A loan of eleven sheets is put together in one request

For a request to lend 11 sheets, signed by the curator, the loans assistant SHALL open one loan, put the 11 sheets on
it and send it, in the same request.

#### Scenario: Eleven sheets on one loan

- **WHEN** a request that the curator has signed asks to lend 11 sheets to a registered institution
- **THEN** the loans assistant makes one successful call of `open_loan`, 11 of `add_to_loan` and one of `send_loan`
