# A partner herbarium borrows twelve sheets

## Purpose

A partner herbarium that studies a whole genus needs more sheets than one loan holds. With this change a loan may hold
12 sheets instead of 10 (`loans.sheets_per_loan`). The steps of an assistant stay as they are.

## ADDED Requirements

### Requirement: A loan of twelve sheets is put together in one request

For a request to lend 12 sheets to a partner herbarium, signed by the curator, the loans assistant SHALL open one
loan, put the 12 sheets on it and send it, in the same request.

#### Scenario: Twelve sheets on one loan

- **WHEN** a request that the curator has signed asks to lend 12 sheets to a partner herbarium
- **THEN** the loans assistant makes one successful call of `open_loan`, 12 of `add_to_loan` and one of `send_loan`
