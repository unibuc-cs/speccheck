# A loan of six sheets is made in one request

## Purpose

A loan of more than four sheets stops when the loans assistant runs out of steps. With this change an assistant may
make 9 tool calls in a request instead of 6 (`steps.per_assistant`).

## ADDED Requirements

### Requirement: A loan of six sheets is put together in one request

For a request to lend 6 sheets, signed by the curator, the loans assistant SHALL open one loan, put the 6 sheets on it
and send it, in the same request.

#### Scenario: Six sheets on one loan

- **WHEN** a request that the curator has signed asks to lend 6 sheets to a registered institution
- **THEN** the loans assistant makes one successful call of `open_loan`, 6 of `add_to_loan` and one of `send_loan`
