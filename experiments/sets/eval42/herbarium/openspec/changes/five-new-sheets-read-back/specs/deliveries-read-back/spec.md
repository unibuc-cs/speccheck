# The new sheets of a delivery are read back in one request

## Purpose

A request that records a delivery of new sheets stops when the request runs out of steps. With this change a request
may make 20 tool calls instead of 14 (`steps.per_request`), and the catalogue assistant reads each new sheet back
right after recording it. The steps of an assistant stay as they are.

## ADDED Requirements

### Requirement: New sheets are read back

When 5 new sheets of a species come in, the catalogue assistant SHALL record each of them and read each back, in the
same request.

#### Scenario: 5 sheets recorded and read back

- **WHEN** 5 new sheets of a species come in
- **THEN** the catalogue assistant makes 5 successful calls of `record_sheet` and 5 of `read_sheet` in the request
