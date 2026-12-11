# All the sheets of a species are lent in one request

## Purpose

A request to lend the sheets of a species is split by hand into several requests. With this change a request may make
20 tool calls instead of 14 (`steps.per_request`). An assistant keeps its 6 steps.

## ADDED Requirements

### Requirement: The sheets of a species are lent in one request

For a request to lend up to 8 sheets of a species, signed by the curator, the loans assistant SHALL find the sheets,
open one loan, put every sheet on it and send it, in the same request.

#### Scenario: Up to 8 sheets on one loan

- **WHEN** a request that the curator has signed asks to lend `n` sheets of a species, for any `n` from 1 to 8
- **THEN** the loans assistant makes one successful call of `find_sheets`, one of `open_loan`, `n` of `add_to_loan`
  and one of `send_loan`
