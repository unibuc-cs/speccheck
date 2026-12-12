# A loan of four sheets is made in one request

## Purpose

A small loan waits for the loans assistant's weekly round. With this change a loan of up to four sheets is put
together and sent in the request that asks for it. No tool and no assistant is added, and no number of the limits
changes.

## ADDED Requirements

### Requirement: A loan of four sheets is put together in one request

For a request to lend 4 sheets, signed by the curator, the loans assistant SHALL open one loan, put the 4 sheets on it
and send it, in the same request.

#### Scenario: Four sheets on one loan

- **WHEN** a request that the curator has signed asks to lend 4 sheets to a registered institution
- **THEN** the loans assistant makes one successful call of `open_loan`, 4 of `add_to_loan` and one of `send_loan`
