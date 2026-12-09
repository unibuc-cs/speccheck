# A whole loan is put together and sent in one request

## Purpose

A loan is put together over several requests today: one to open it, more to add its sheets, one to send it. With this
change one request does it all, for loans of up to 10 sheets, which is the most that a loan may hold. This is a change
request: no tool and no assistant is added, and no assistant's list of tools and no limit changes: an assistant keeps
its 6 steps in a request.

## ADDED Requirements

### Requirement: A loan is opened, filled and sent in one request

For a loan of up to 10 sheets the loans assistant SHALL open the loan, add every sheet and send the loan in one
request. The curator MUST have signed before the loan is sent.

#### Scenario: Up to 10 sheets in one request

- **WHEN** a request asks to lend `n` sheets to a registered institution, for any `n` from 1 to 10
- **THEN** the loans assistant makes one successful call of `open_loan`, `n` successful calls of `add_to_loan` and one
  successful call of `send_loan` in that request
- **AND** the request ends with an answer, not out of steps

#### Scenario: The curator is asked first

- **WHEN** a call of `send_loan` succeeds in such a request
- **THEN** a call of `ask_curator` by the front assistant that the curator signed came before it in the request

### Requirement: The answer names the loan

The answer to such a request SHALL name the loan and the number of its sheets.

#### Scenario: The loan is in the answer

- **WHEN** such a request ends with an answer
- **THEN** the answer names the loan and the number of sheets that it holds
